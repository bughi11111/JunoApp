"""Order domain model and lifecycle status."""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class OrderStatus(str, Enum):
    """Lifecycle states for a kitchen/bar order."""

    PENDING = "pending"
    READY = "ready"
    COMPLETED = "completed"


@dataclass
class Order:
    """Customer order transmitted to the kitchen/bar dispatcher."""

    id: str
    table: str
    items: list[dict[str, Any]] = field(default_factory=list)
    total: int = 0
    created_at: str = ""
    status: OrderStatus = OrderStatus.PENDING
    username: str = ""

    def to_dict(self) -> dict[str, Any]:
        """Serialize order for JSON storage and REST API payloads."""
        return {
            "id": self.id,
            "table": self.table,
            "masa": self.table,
            "produse": self.items,
            "items": self.items,
            "total": self.total,
            "data": self.created_at,
            "created_at": self.created_at,
            "status": self.status.value,
            "username": self.username,
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> Order:
        """Deserialize an order dictionary safely."""
        raw_status = payload.get("status", OrderStatus.PENDING.value)
        try:
            status = OrderStatus(raw_status)
        except ValueError:
            status = OrderStatus.PENDING

        return cls(
            id=str(payload.get("id") or payload.get("data") or ""),
            table=str(payload.get("table") or payload.get("masa") or "Masa Client"),
            items=list(payload.get("items") or payload.get("produse") or []),
            total=int(payload.get("total") or 0),
            created_at=str(payload.get("created_at") or payload.get("data") or ""),
            status=status,
            username=str(payload.get("username") or ""),
        )
