"""Order repository communicating with the Flask REST backend (with offline JSON fallback)."""

from __future__ import annotations

import json
from pathlib import Path

import requests

from app.models.order import Order, OrderStatus


class OrderRepository:
    """Transmits orders to the Kitchen Display backend and polls ready notifications."""

    def __init__(
        self,
        api_base_url: str,
        fallback_file: Path,
        timeout_seconds: float = 2.0,
    ) -> None:
        self._api_base_url = api_base_url.rstrip("/")
        self._fallback_file = Path(fallback_file)
        self._timeout = timeout_seconds

    def submit_order(self, order: Order) -> tuple[Order, bool]:
        """Submit order to REST API; falls back to local JSON if backend is unreachable.

        Returns (order, sent_to_server).
        """
        payload = order.to_dict()
        try:
            response = requests.post(
                f"{self._api_base_url}/api/orders",
                json=payload,
                timeout=self._timeout,
            )
            response.raise_for_status()
            data = response.json()
            saved = Order.from_dict(data.get("order", payload))
            return saved, True
        except requests.RequestException:
            self._append_local_order(order)
            return order, False

    def fetch_ready_orders(self, username: str | None = None) -> list[Order]:
        """Fetch orders marked as ready by the kitchen."""
        try:
            params: dict[str, str] = {"status": OrderStatus.READY.value}
            if username:
                params["username"] = username
            response = requests.get(
                f"{self._api_base_url}/api/orders",
                params=params,
                timeout=self._timeout,
            )
            response.raise_for_status()
            data = response.json()
            return [Order.from_dict(item) for item in data.get("orders", [])]
        except requests.RequestException:
            return []

    def acknowledge_order(self, order_id: str) -> bool:
        """Acknowledge a ready notification so it is not displayed repeatedly."""
        try:
            response = requests.post(
                f"{self._api_base_url}/api/orders/{order_id}/ack",
                timeout=self._timeout,
            )
            response.raise_for_status()
            return True
        except requests.RequestException:
            return False

    def _append_local_order(self, order: Order) -> None:
        self._fallback_file.parent.mkdir(parents=True, exist_ok=True)
        existing: list[dict[str, object]] = []
        if self._fallback_file.exists():
            try:
                with self._fallback_file.open("r", encoding="utf-8") as handle:
                    existing = json.load(handle)
            except (json.JSONDecodeError, OSError):
                existing = []

        existing.append(order.to_dict())
        with self._fallback_file.open("w", encoding="utf-8") as handle:
            json.dump(existing, handle, indent=2, ensure_ascii=False)
