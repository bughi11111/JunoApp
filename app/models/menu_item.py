"""Menu item and shopping cart item domain models."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class MenuItem:
    """Single item in the restaurant/wine garden catalog."""

    id: str
    category: str
    name: str
    price: int
    currency: str
    description: str

    @property
    def formatted_price(self) -> str:
        """Return display price string such as '28 RON'."""
        return f"{self.price} {self.currency}"


@dataclass
class CartItem:
    """Line item in the active shopping cart."""

    menu_item: MenuItem
    quantity: int = 1

    @property
    def subtotal(self) -> int:
        """Total price for this line item."""
        return self.menu_item.price * self.quantity

    def to_order_dict(self) -> dict[str, object]:
        """Serialize line item for order submission."""
        return {
            "id": self.menu_item.id,
            "nume": self.menu_item.name,
            "pret": self.menu_item.formatted_price,
            "price": self.menu_item.price,
            "quantity": self.quantity,
            "subtotal": self.subtotal,
        }
