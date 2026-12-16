"""Table reservation business logic."""

from __future__ import annotations

from dataclasses import dataclass

from app.models.reservation import Reservation
from app.repositories.reservation_repository import (
    ReservationRepository,
    TableAlreadyReservedError,
)


@dataclass(frozen=True)
class ReservationResult:
    """Outcome of a reservation request."""

    success: bool
    message: str
    reservations: list[Reservation]


class ReservationService:
    """Coordinates table availability checks, bookings, and active table context."""

    def __init__(self, repository: ReservationRepository, table_count: int = 10) -> None:
        self._repo = repository
        self._table_count = table_count
        self._active_table_label: str = "Bar / Walk-in"

    @property
    def table_count(self) -> int:
        """Total number of tables in the venue."""
        return self._table_count

    @property
    def active_table_label(self) -> str:
        """Table label used when submitting orders from the cart."""
        return self._active_table_label

    @active_table_label.setter
    def active_table_label(self, value: str) -> None:
        self._active_table_label = value.strip() or "Bar / Walk-in"

    def get_reserved_tables(self, time_slot: str) -> set[int]:
        """Return reserved table numbers for the requested slot (or all if slot empty)."""
        if not time_slot:
            return set()
        return self._repo.get_reserved_tables(time_slot)

    def book_tables(
        self,
        username: str,
        table_numbers: list[int],
        time_slot: str,
        duration: str,
    ) -> ReservationResult:
        """Validate and persist a table reservation."""
        if not time_slot:
            return ReservationResult(False, "Please select a time slot.", [])
        if not duration:
            return ReservationResult(False, "Please select a duration.", [])
        if not table_numbers:
            return ReservationResult(False, "Please select at least one table.", [])

        sorted_tables = sorted(set(table_numbers))
        try:
            created = self._repo.create_many(
                username=username,
                table_numbers=sorted_tables,
                time_slot=time_slot,
                duration=duration,
            )
        except TableAlreadyReservedError:
            return ReservationResult(
                False,
                "One of the selected tables was just booked for this time slot.",
                [],
            )

        if len(sorted_tables) == 1:
            self._active_table_label = f"Table {sorted_tables[0]}"
        else:
            joined = ", ".join(str(num) for num in sorted_tables)
            self._active_table_label = f"Tables {joined}"

        return ReservationResult(
            True,
            f"Booked {self._active_table_label} at {time_slot} ({duration}).",
            created,
        )

    def get_user_reservations(self, username: str) -> list[Reservation]:
        """Return bookings belonging to a user."""
        return self._repo.get_for_user(username)
