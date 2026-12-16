"""ViewModel for table reservation flow."""

from __future__ import annotations

from app.services.auth_service import AuthService
from app.services.reservation_service import ReservationResult, ReservationService


class ReservationViewModel:
    """Holds reservation selection state and coordinates validation/booking."""

    def __init__(
        self,
        reservation_service: ReservationService,
        auth_service: AuthService,
        time_slots: tuple[str, ...],
        durations: tuple[str, ...],
    ) -> None:
        self._service = reservation_service
        self._auth = auth_service
        self.time_slots = time_slots
        self.durations = durations

        self.selected_time_slot: str = ""
        self.selected_duration: str = ""
        self.selected_tables: list[int] = []
        self.reserved_tables: set[int] = set()
        self.status_message: str = "Select a time slot, duration, and table"

    @property
    def table_count(self) -> int:
        """Number of tables in the venue."""
        return self._service.table_count

    @property
    def can_confirm(self) -> bool:
        """Return True when time slot, duration, and at least one table are selected."""
        return bool(self.selected_time_slot and self.selected_duration and self.selected_tables)

    def refresh_availability(self) -> None:
        """Reload reserved tables for the currently selected time slot."""
        self.reserved_tables = self._service.get_reserved_tables(self.selected_time_slot)
        # Drop any pending table selections that became reserved
        self.selected_tables = [t for t in self.selected_tables if t not in self.reserved_tables]
        self._update_status()

    def select_time_slot(self, slot: str) -> None:
        """Update selected time slot and refresh table availability."""
        self.selected_time_slot = slot
        self.refresh_availability()

    def select_duration(self, duration: str) -> None:
        """Update selected duration."""
        self.selected_duration = duration
        self._update_status()

    def toggle_table(self, table_number: int) -> bool:
        """Toggle table selection if free. Returns False if table is reserved."""
        if table_number in self.reserved_tables:
            self.status_message = f"Table {table_number} is already reserved at {self.selected_time_slot}."
            return False

        if table_number in self.selected_tables:
            self.selected_tables.remove(table_number)
        else:
            self.selected_tables.append(table_number)

        self._update_status()
        return True

    def get_table_state(self, table_number: int) -> str:
        """Return visual state for a table button: 'reserved', 'selected', or 'free'."""
        if table_number in self.reserved_tables:
            return "reserved"
        if table_number in self.selected_tables:
            return "selected"
        return "free"

    def confirm(self) -> ReservationResult:
        """Persist the selected reservation and reset temporary selection."""
        result = self._service.book_tables(
            username=self._auth.current_username,
            table_numbers=self.selected_tables,
            time_slot=self.selected_time_slot,
            duration=self.selected_duration,
        )
        if result.success:
            self.selected_tables = []
            self.refresh_availability()
        self.status_message = result.message
        return result

    def _update_status(self) -> None:
        if self.can_confirm:
            tables_str = ", ".join(str(t) for t in sorted(self.selected_tables))
            self.status_message = f"Ready: Table {tables_str} at {self.selected_time_slot} ({self.selected_duration})"
            return

        missing: list[str] = []
        if not self.selected_time_slot:
            missing.append("time")
        if not self.selected_duration:
            missing.append("duration")
        if not self.selected_tables:
            missing.append("table")
        self.status_message = f"Select {', '.join(missing)} to continue"
