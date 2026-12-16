"""Thread-safe JSON storage for kitchen/bar orders."""

from __future__ import annotations

import json
import threading
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from app.models.order import Order, OrderStatus


class OrderStorage:
    """Persists orders in a JSON file with thread-safe locking."""

    def __init__(self, storage_path: Path) -> None:
        self._path = Path(storage_path)
        self._lock = threading.Lock()

    def _read_all_unlocked(self) -> list[Order]:
        if not self._path.exists():
            return []
        try:
            with self._path.open("r", encoding="utf-8") as handle:
                raw = json.load(handle)
        except (json.JSONDecodeError, OSError):
            return []
        return [Order.from_dict(entry) for entry in raw if isinstance(entry, dict)]

    def _write_all_unlocked(self, orders: list[Order]) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        with self._path.open("w", encoding="utf-8") as handle:
            json.dump([o.to_dict() for o in orders], handle, indent=2, ensure_ascii=False)

    def list_orders(
        self,
        status: str | None = None,
        username: str | None = None,
    ) -> list[Order]:
        """Return orders filtered optionally by status and username."""
        with self._lock:
            orders = self._read_all_unlocked()
        if status:
            orders = [o for o in orders if o.status.value == status]
        if username:
            orders = [o for o in orders if o.username == username]
        return orders

    def create_order(self, payload: dict[str, Any]) -> Order:
        """Create and persist a new pending order."""
        now_str = datetime.now().strftime("%H:%M:%S")
        order_id = str(payload.get("id") or f"{datetime.now().strftime('%H%M%S')}-{uuid.uuid4().hex[:6]}")
        items = list(payload.get("items") or payload.get("produse") or [])
        total = int(payload.get("total") or 0)
        order = Order(
            id=order_id,
            table=str(payload.get("table") or payload.get("masa") or "Bar / Walk-in"),
            items=items,
            total=total,
            created_at=str(payload.get("created_at") or payload.get("data") or now_str),
            status=OrderStatus.PENDING,
            username=str(payload.get("username") or ""),
        )
        with self._lock:
            orders = self._read_all_unlocked()
            orders.append(order)
            self._write_all_unlocked(orders)
        return order

    def update_status(self, order_id: str, new_status: OrderStatus) -> Order | None:
        """Transition an order to a new status; returns None if not found."""
        with self._lock:
            orders = self._read_all_unlocked()
            target: Order | None = None
            for order in orders:
                if order.id == order_id:
                    order.status = new_status
                    target = order
                    break
            if target is not None:
                self._write_all_unlocked(orders)
            return target
