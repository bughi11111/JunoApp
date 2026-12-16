"""ViewModel for the Shopping Cart and Order Checkout screen."""

from __future__ import annotations

from app.models.menu_item import CartItem
from app.services.auth_service import AuthService
from app.services.cart_service import CartService
from app.services.order_service import OrderService, OrderSubmitResult
from app.services.reservation_service import ReservationService


class CartViewModel:
    """Exposes cart items, quantity controls, table selection, and order submission."""

    def __init__(
        self,
        cart_service: CartService,
        order_service: OrderService,
        reservation_service: ReservationService,
        auth_service: AuthService,
        kitchen_display_url: str = "http://127.0.0.1:5000/",
    ) -> None:
        self._cart = cart_service
        self._orders = order_service
        self._reservations = reservation_service
        self._auth = auth_service
        self.kitchen_display_url = kitchen_display_url

    @property
    def items(self) -> list[CartItem]:
        """Current items in cart."""
        return self._cart.items

    @property
    def total_amount(self) -> int:
        """Total cart value in RON."""
        return self._cart.total_amount

    @property
    def total_count(self) -> int:
        """Total number of units in cart."""
        return self._cart.total_count

    @property
    def is_empty(self) -> bool:
        """Whether the cart is empty."""
        return self._cart.is_empty

    @property
    def active_table(self) -> str:
        """Active table label for the order."""
        return self._reservations.active_table_label

    def set_table_label(self, label: str) -> None:
        """Allow overriding table label from cart screen."""
        self._reservations.active_table_label = label

    def available_table_options(self) -> list[str]:
        """Return list of selectable table labels for the cart spinner."""
        options = ["Bar / Walk-in"] + [
            f"Table {i}" for i in range(1, self._reservations.table_count + 1)
        ]
        if self.active_table not in options:
            options.insert(0, self.active_table)
        return options

    def increment_item(self, item_id: str) -> None:
        """Increase item quantity by 1."""
        self._cart.increment(item_id)

    def decrement_item(self, item_id: str) -> None:
        """Decrease item quantity by 1."""
        self._cart.decrement(item_id)

    def clear_cart(self) -> None:
        """Remove all items from cart."""
        self._cart.clear()

    def submit_order(self) -> OrderSubmitResult:
        """Submit order to the kitchen backend."""
        return self._orders.place_order(
            table_label=self.active_table,
            username=self._auth.current_username,
        )
