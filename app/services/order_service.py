"""Order submission and kitchen notification polling service."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from datetime import datetime

from app.models.order import Order, OrderStatus
from app.repositories.order_repository import OrderRepository
from app.services.cart_service import CartService


@dataclass(frozen=True)
class OrderSubmitResult:
    """Outcome of submitting the current cart as an order."""

    success: bool
    sent_to_server: bool
    message: str
    order: Order | None = None


class OrderService:
    """Handles building orders from the cart and polling ready notifications."""

    def __init__(self, repository: OrderRepository, cart_service: CartService) -> None:
        self._repo = repository
        self._cart = cart_service
        self._acknowledged_ids: set[str] = set()

    def place_order(self, table_label: str, username: str) -> OrderSubmitResult:
        """Convert cart contents into an order and send to the backend."""
        if self._cart.is_empty:
            return OrderSubmitResult(False, False, "Your cart is empty.")

        now_str = datetime.now().strftime("%H:%M:%S")
        order_id = f"{datetime.now().strftime('%H%M%S')}-{uuid.uuid4().hex[:6]}"
        items_payload = [item.to_order_dict() for item in self._cart.items]
        order = Order(
            id=order_id,
            table=table_label or "Bar / Walk-in",
            items=items_payload,
            total=self._cart.total_amount,
            created_at=now_str,
            status=OrderStatus.PENDING,
            username=username,
        )

        saved_order, sent_to_server = self._repo.submit_order(order)
        self._cart.clear()

        if sent_to_server:
            msg = f"Order #{saved_order.id} sent to the kitchen!"
        else:
            msg = f"Order #{saved_order.id} saved locally (kitchen display offline)."
        return OrderSubmitResult(True, sent_to_server, msg, saved_order)

    def poll_ready_orders(self, username: str | None = None) -> list[Order]:
        """Return newly ready orders that haven't been acknowledged by this client yet."""
        ready_orders = self._repo.fetch_ready_orders(username=username)
        fresh: list[Order] = []
        for order in ready_orders:
            if order.id not in self._acknowledged_ids:
                self._acknowledged_ids.add(order.id)
                self._repo.acknowledge_order(order.id)
                fresh.append(order)
        return fresh
