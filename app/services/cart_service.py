"""Reactive shopping cart service."""

from __future__ import annotations

from collections.abc import Callable

from app.models.menu_item import CartItem, MenuItem


class CartService:
    """Manages shopping cart line items, quantities, totals, and observers."""

    def __init__(self) -> None:
        self._items: dict[str, CartItem] = {}
        self._listeners: list[Callable[[], None]] = []

    def subscribe(self, callback: Callable[[], None]) -> None:
        """Register a listener invoked whenever cart contents change."""
        if callback not in self._listeners:
            self._listeners.append(callback)

    def _notify(self) -> None:
        for callback in list(self._listeners):
            callback()

    @property
    def items(self) -> list[CartItem]:
        """Return snapshot list of items currently in the cart."""
        return list(self._items.values())

    @property
    def total_amount(self) -> int:
        """Total cart value in RON."""
        return sum(item.subtotal for item in self._items.values())

    @property
    def total_count(self) -> int:
        """Total unit count across all items in the cart."""
        return sum(item.quantity for item in self._items.values())

    @property
    def is_empty(self) -> bool:
        """Return True when the cart has no items."""
        return len(self._items) == 0

    def add_item(self, menu_item: MenuItem) -> None:
        """Add one unit of the given menu item to the cart."""
        if menu_item.id in self._items:
            self._items[menu_item.id].quantity += 1
        else:
            self._items[menu_item.id] = CartItem(menu_item=menu_item, quantity=1)
        self._notify()

    def increment(self, item_id: str) -> None:
        """Increase item quantity by 1."""
        if item_id in self._items:
            self._items[item_id].quantity += 1
            self._notify()

    def decrement(self, item_id: str) -> None:
        """Decrease item quantity by 1, removing item when quantity reaches 0."""
        if item_id not in self._items:
            return
        if self._items[item_id].quantity <= 1:
            del self._items[item_id]
        else:
            self._items[item_id].quantity -= 1
        self._notify()

    def remove_item(self, item_id: str) -> None:
        """Remove an item completely from the cart."""
        if item_id in self._items:
            del self._items[item_id]
            self._notify()

    def clear(self) -> None:
        """Empty the cart."""
        if self._items:
            self._items.clear()
            self._notify()
