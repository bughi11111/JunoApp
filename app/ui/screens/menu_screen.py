"""Menu catalog screen."""

from __future__ import annotations

from kivy.app import App
from kivy.properties import NumericProperty, ObjectProperty
from kivy.uix.screenmanager import Screen

from app.models.menu_item import MenuItem
from app.ui.widgets.common import show_toast
from app.ui.widgets.menu_widgets import CategoryHeader, ProductCard
from app.viewmodels.menu_viewmodel import MenuViewModel


class MenuScreen(Screen):
    """Displays categorized menu items and allows adding products to the cart."""

    view_model: MenuViewModel | None = ObjectProperty(None, allownone=True)
    cart_count = NumericProperty(0)
    _loaded: bool = False

    def on_pre_enter(self, *args) -> None:
        app = App.get_running_app()
        self.cart_count = app.cart_service.total_count
        if not self._loaded:
            self._populate_menu()
            self._loaded = True

    def _populate_menu(self) -> None:
        vm = self._resolve_vm()
        container = self.ids.menu_container
        container.clear_widgets()

        grouped = vm.get_grouped_menu()
        for category, items in grouped.items():
            container.add_widget(CategoryHeader(title=category))
            for item in items:
                card = ProductCard(
                    item_id=item.id,
                    name=item.name,
                    description=item.description,
                    price_text=item.formatted_price,
                    add_callback=lambda _w, product=item: self._on_add_item(product),
                )
                container.add_widget(card)

    def _on_add_item(self, item: MenuItem) -> None:
        vm = self._resolve_vm()
        self.cart_count = vm.add_to_cart(item)
        show_toast("Added to Cart", f"{item.name}\n({item.formatted_price})", duration=1.1)

    def _resolve_vm(self) -> MenuViewModel:
        if self.view_model is None:
            self.view_model = App.get_running_app().menu_vm
        return self.view_model
