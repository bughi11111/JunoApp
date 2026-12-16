"""Menu catalog and cart row widgets."""

from __future__ import annotations

from kivy.properties import NumericProperty, ObjectProperty, StringProperty
from kivy.uix.boxlayout import BoxLayout


class CategoryHeader(BoxLayout):
    """Section header for a menu category."""

    title = StringProperty("")


class ProductCard(BoxLayout):
    """Card displaying a single menu product and an Add (+) action."""

    item_id = StringProperty("")
    name = StringProperty("")
    description = StringProperty("")
    price_text = StringProperty("")
    add_callback = ObjectProperty(None, allownone=True)


class CartItemRow(BoxLayout):
    """Row inside the Cart screen with quantity increment/decrement controls."""

    item_id = StringProperty("")
    name = StringProperty("")
    unit_price_text = StringProperty("")
    subtotal_text = StringProperty("")
    quantity = NumericProperty(1)
    increment_callback = ObjectProperty(None, allownone=True)
    decrement_callback = ObjectProperty(None, allownone=True)
