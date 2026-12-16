"""Home dashboard screen."""

from __future__ import annotations

from kivy.app import App
from kivy.properties import NumericProperty, ObjectProperty, StringProperty
from kivy.uix.screenmanager import Screen

from app.ui.widgets.common import NavMenuDropdown


class HomeScreen(Screen):
    """Main landing screen with navigation, hero banner, and quick actions."""

    nav_dropdown = ObjectProperty(None, allownone=True)
    cart_count = NumericProperty(0)
    greeting_text = StringProperty("Welcome to Juno Wine Garden")

    def on_pre_enter(self, *args) -> None:
        app = App.get_running_app()
        self.cart_count = app.cart_service.total_count
        username = app.auth_service.current_username
        self.greeting_text = (
            f"Welcome, {username}!" if username and username != "guest" else "Welcome to Juno Wine Garden"
        )

    def open_nav_menu(self, anchor_widget) -> None:
        """Open top-left navigation dropdown."""
        if self.nav_dropdown is None:
            self.nav_dropdown = NavMenuDropdown()
        self.nav_dropdown.open(anchor_widget)
