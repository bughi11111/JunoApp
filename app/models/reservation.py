"""Table reservation domain model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Reservation:
    """Persisted table booking for a time slot."""

    id: int | None
    username: str
    table_number: int
    time_slot: str
    duration: str
    created_at: str = ""
