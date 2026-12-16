"""Main Kivy application class with Dependency Injection and navigation."""

from __future__ import annotations

import threading
from pathlib import Path
from urllib.parse import urlparse

import requests
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.screenmanager import ScreenManager, SlideTransition
from kivy.utils import escape_markup

from app.core.config import AppConfig, KV_DIR, LEGACY_DB_PATH
from app.core.database import DatabaseManager
from app.models.order import Order
from app.repositories.menu_repository import MenuRepository
from app.repositories.order_repository import OrderRepository
from app.repositories.reservation_repository import ReservationRepository
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService
from app.services.cart_service import CartService
from app.services.order_service import OrderService
from app.services.reservation_service import ReservationService
from app.ui.screens.cart_screen import CartScreen
from app.ui.screens.home_screen import HomeScreen
from app.ui.screens.login_screen import LoginScreen
from app.ui.screens.menu_screen import MenuScreen
from app.ui.screens.reservation_screen import ReservationScreen
from app.viewmodels.auth_viewmodel import AuthViewModel
from app.viewmodels.cart_viewmodel import CartViewModel
from app.viewmodels.menu_viewmodel import MenuViewModel
from app.viewmodels.reservation_viewmodel import ReservationViewModel

_KV_LOAD_ORDER = (
    "theme.kv",
    "widgets.kv",
    "login.kv",
    "home.kv",
    "menu.kv",
    "reservation.kv",
    "cart.kv",
)

_SCREEN_ORDER = ("login", "home", "menu", "reservation", "cart")


class JunoApp(App):
    """Root application orchestrating services, ViewModels, and Kivy screens."""

    def __init__(self, config: AppConfig | None = None, **kwargs) -> None:
        super().__init__(**kwargs)
        self.config_data = config or AppConfig()
        self.title = self.config_data.app_title
        self._poll_lock = threading.Lock()
        self._poll_event = None
        self._embedded_server = None

        # Core & Repositories
        self.db_manager = DatabaseManager(
            db_path=self.config_data.db_path,
            legacy_db_path=LEGACY_DB_PATH,
        )
        self.db_manager.initialize()

        self.user_repo = UserRepository(self.db_manager)
        self.menu_repo = MenuRepository(self.config_data.menu_file)
        self.reservation_repo = ReservationRepository(self.db_manager)
        self.order_repo = OrderRepository(
            api_base_url=self.config_data.api_base_url,
            fallback_file=self.config_data.orders_fallback_file,
        )

        # Services
        self.auth_service = AuthService(self.user_repo)
        self.cart_service = CartService()
        self.reservation_service = ReservationService(
            self.reservation_repo,
            table_count=self.config_data.table_count,
        )
        self.order_service = OrderService(self.order_repo, self.cart_service)

        # ViewModels
        self.auth_vm = AuthViewModel(self.auth_service)
        self.menu_vm = MenuViewModel(self.menu_repo, self.cart_service)
        self.reservation_vm = ReservationViewModel(
            self.reservation_service,
            self.auth_service,
            self.config_data.time_slots,
            self.config_data.durations,
        )
        self.cart_vm = CartViewModel(
            self.cart_service,
            self.order_service,
            self.reservation_service,
            self.auth_service,
            kitchen_display_url=f"{self.config_data.api_base_url.rstrip('/')}/",
        )

    def asset_image(self, filename: str) -> str:
        """Resolve asset image path for KV bindings."""
        return self.config_data.image_path(filename)

    def build(self) -> ScreenManager:
        """Load KV templates and assemble the ScreenManager."""
        self._load_kv_files(KV_DIR)

        sm = ScreenManager(transition=SlideTransition(duration=0.2))
        sm.add_widget(LoginScreen(name="login", view_model=self.auth_vm))
        sm.add_widget(HomeScreen(name="home"))
        sm.add_widget(MenuScreen(name="menu", view_model=self.menu_vm))
        sm.add_widget(ReservationScreen(name="reservation", view_model=self.reservation_vm))
        sm.add_widget(CartScreen(name="cart", view_model=self.cart_vm))

        self.cart_service.subscribe(self._sync_cart_badges)
        return sm

    def on_start(self) -> None:
        """Ensure local backend is reachable and start polling for kitchen notifications."""
        self._ensure_local_backend()
        self._poll_event = Clock.schedule_interval(
            self._trigger_notification_poll,
            self.config_data.notification_poll_interval,
        )

    def on_stop(self) -> None:
        """Clean up scheduled timers and embedded server on shutdown."""
        if self._poll_event is not None:
            self._poll_event.cancel()
            self._poll_event = None
        if self._embedded_server is not None:
            self._embedded_server.shutdown()
            self._embedded_server = None

    def _ensure_local_backend(self) -> None:
        """Start the local Flask KDS server in a daemon thread if not already running."""
        base_url = self.config_data.api_base_url.rstrip("/")
        parsed = urlparse(base_url)
        if parsed.hostname not in ("127.0.0.1", "localhost"):
            return

        def boot_if_needed() -> None:
            try:
                resp = requests.get(f"{base_url}/api/health", timeout=0.6)
                if resp.ok:
                    return
            except requests.RequestException:
                pass

            try:
                from werkzeug.serving import make_server

                from backend.server import create_app

                flask_app = create_app(storage_path=self.config_data.orders_fallback_file)
                port = parsed.port or 5000
                server = make_server("127.0.0.1", port, flask_app, threaded=True)
                self._embedded_server = server
                server.serve_forever()
            except OSError:
                # Port already bound by an external run_backend.py instance
                pass

        threading.Thread(target=boot_if_needed, daemon=True).start()

    def navigate_to(self, screen_name: str) -> None:
        """Navigate between screens with intuitive slide direction."""
        if not self.root or screen_name not in self.root.screen_names:
            return
        current_name = self.root.current
        if current_name == screen_name:
            return

        if current_name in _SCREEN_ORDER and screen_name in _SCREEN_ORDER:
            direction = (
                "left"
                if _SCREEN_ORDER.index(screen_name) > _SCREEN_ORDER.index(current_name)
                else "right"
            )
            self.root.transition = SlideTransition(direction=direction, duration=0.2)
        self.root.current = screen_name

    def logout(self) -> None:
        """Log out current user, clear cart, and return to login screen."""
        self.auth_vm.logout()
        self.cart_service.clear()
        self.navigate_to("login")

    def _sync_cart_badges(self) -> None:
        if not self.root:
            return
        count = self.cart_service.total_count
        for screen_name in ("home", "menu"):
            if screen_name in self.root.screen_names:
                self.root.get_screen(screen_name).cart_count = count

    def _trigger_notification_poll(self, _dt: float) -> None:
        if self.auth_service.current_user is None:
            return
        if not self._poll_lock.acquire(blocking=False):
            return

        username = self.auth_service.current_username

        def worker() -> None:
            try:
                ready_orders = self.order_service.poll_ready_orders(username=username)
                for order in ready_orders:
                    Clock.schedule_once(lambda _t, o=order: self._show_order_ready_popup(o), 0)
            finally:
                self._poll_lock.release()

        threading.Thread(target=worker, daemon=True).start()

    def _show_order_ready_popup(self, order: Order) -> None:
        product_lines = "\n".join(
            f"• {int(item.get('quantity', 1))}x {escape_markup(str(item.get('nume', 'Item')))}"
            for item in order.items
        )
        safe_id = escape_markup(order.id)
        safe_table = escape_markup(order.table)
        body = (
            f"[size=18sp][b]Order #{safe_id}[/b][/size]\n"
            f"({safe_table})\n\n"
            f"Your order is ready:\n[b]{product_lines}[/b]\n\n"
            "We are waiting for you at the bar!"
        )
        label = Label(text=body, markup=True, halign="center", valign="middle", line_height=1.2)
        label.bind(size=lambda lbl, sz: setattr(lbl, "text_size", (sz[0] - 20, None)))
        Popup(
            title=self.config_data.app_title,
            content=label,
            size_hint=(None, None),
            size=("320dp", "300dp"),
        ).open()

    @staticmethod
    def _load_kv_files(kv_dir: Path) -> None:
        for filename in _KV_LOAD_ORDER:
            kv_path = kv_dir / filename
            if kv_path.exists():
                Builder.load_file(str(kv_path))
