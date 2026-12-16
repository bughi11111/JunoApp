"""Shopping cart and order checkout screen."""

from __future__ import annotations

import webbrowser

from kivy.app import App
from kivy.properties import BooleanProperty, ListProperty, ObjectProperty, StringProperty
from kivy.uix.label import Label
from kivy.uix.screenmanager import Screen

from app.ui.theme import THEME
from app.ui.widgets.common import show_toast
from app.ui.widgets.menu_widgets import CartItemRow
from app.viewmodels.cart_viewmodel import CartViewModel


class CartScreen(Screen):
    """Displays cart line items, table selection, total, and order placement."""

    view_model: CartViewModel | None = ObjectProperty(None, allownone=True)
    total_text = StringProperty("TOTAL: 0 RON")
    selected_table = StringProperty("Bar / Walk-in")
    table_options = ListProperty(["Bar / Walk-in"])
    has_items = BooleanProperty(False)

    def on_pre_enter(self, *args) -> None:
        self.refresh()

    def refresh(self) -> None:
        """Synchronize UI widgets with CartViewModel state."""
        vm = self._resolve_vm()
        self.table_options = vm.available_table_options()
        self.selected_table = vm.active_table
        self.total_text = f"TOTAL: {vm.total_amount} RON"
        self.has_items = not vm.is_empty

        container = self.ids.cart_items_container
        container.clear_widgets()

        if vm.is_empty:
            empty_label = Label(
                text="Your cart is empty.\nExplore Food & Drinks to add items!",
                color=THEME.text_secondary,
                halign="center",
                valign="middle",
                size_hint_y=None,
                height="160dp",
            )
            empty_label.bind(size=lambda lbl, sz: setattr(lbl, "text_size", sz))
            container.add_widget(empty_label)
            return

        for cart_item in vm.items:
            item_id = cart_item.menu_item.id
            row = CartItemRow(
                item_id=item_id,
                name=cart_item.menu_item.name,
                unit_price_text=cart_item.menu_item.formatted_price,
                subtotal_text=f"{cart_item.subtotal} {cart_item.menu_item.currency}",
                quantity=cart_item.quantity,
                increment_callback=lambda _w, iid=item_id: self._increment(iid),
                decrement_callback=lambda _w, iid=item_id: self._decrement(iid),
            )
            container.add_widget(row)

    def on_table_selected(self, table_label: str) -> None:
        """Update target table for the order."""
        self._resolve_vm().set_table_label(table_label)
        self.selected_table = table_label

    def clear_cart(self) -> None:
        """Remove all items from cart."""
        self._resolve_vm().clear_cart()
        self.refresh()

    def place_order(self) -> None:
        """Submit order via CartViewModel, open Kitchen Display, and show confirmation."""
        vm = self._resolve_vm()
        result = vm.submit_order()
        self.refresh()
        if result.success:
            if result.sent_to_server:
                self._open_kitchen_display(vm.kitchen_display_url)
            show_toast("Order Placed", result.message, duration=2.2)
        else:
            show_toast("Cart Empty", result.message, duration=1.5)

    @staticmethod
    def _open_kitchen_display(url: str) -> None:
        try:
            webbrowser.open(url)
        except Exception:
            pass

    def _increment(self, item_id: str) -> None:
        self._resolve_vm().increment_item(item_id)
        self.refresh()

    def _decrement(self, item_id: str) -> None:
        self._resolve_vm().decrement_item(item_id)
        self.refresh()

    def _resolve_vm(self) -> CartViewModel:
        if self.view_model is None:
            self.view_model = App.get_running_app().cart_vm
        return self.view_model
