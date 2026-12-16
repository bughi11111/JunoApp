"""SQLite repository for table reservations."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

from app.core.database import DatabaseManager
from app.models.reservation import Reservation


class TableAlreadyReservedError(Exception):
    """Raised when one or more selected tables are already booked for the slot."""


class ReservationRepository:
    """Persists and queries table bookings."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def get_reserved_tables(self, time_slot: str) -> set[int]:
        """Return set of table numbers already booked for the given time slot."""
        with self._db.connection() as conn:
            rows = conn.execute(
                "SELECT table_number FROM reservations WHERE time_slot = ?",
                (time_slot,),
            ).fetchall()
        return {int(row["table_number"]) for row in rows}

    def get_all_reserved_tables(self) -> set[int]:
        """Return set of all currently reserved table numbers across slots."""
        with self._db.connection() as conn:
            rows = conn.execute("SELECT DISTINCT table_number FROM reservations").fetchall()
        return {int(row["table_number"]) for row in rows}

    def create_many(
        self,
        username: str,
        table_numbers: list[int],
        time_slot: str,
        duration: str,
    ) -> list[Reservation]:
        """Atomically persist reservations for one or more tables in a time slot."""
        now = datetime.now(timezone.utc).isoformat()
        created: list[Reservation] = []
        try:
            with self._db.connection() as conn:
                for table_num in table_numbers:
                    cursor = conn.execute(
                        """
                        INSERT INTO reservations (username, table_number, time_slot, duration, created_at)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                        (username, table_num, time_slot, duration, now),
                    )
                    created.append(
                        Reservation(
                            id=int(cursor.lastrowid or 0),
                            username=username,
                            table_number=table_num,
                            time_slot=time_slot,
                            duration=duration,
                            created_at=now,
                        )
                    )
        except sqlite3.IntegrityError as exc:
            raise TableAlreadyReservedError(
                f"One or more tables are already reserved at {time_slot}"
            ) from exc

        return created

    def get_for_user(self, username: str) -> list[Reservation]:
        """Return all reservations made by a specific user."""
        with self._db.connection() as conn:
            rows = conn.execute(
                """
                SELECT id, username, table_number, time_slot, duration, created_at
                FROM reservations
                WHERE username = ?
                ORDER BY id DESC
                """,
                (username,),
            ).fetchall()
        return [
            Reservation(
                id=row["id"],
                username=row["username"],
                table_number=row["table_number"],
                time_slot=row["time_slot"],
                duration=row["duration"],
                created_at=row["created_at"],
            )
            for row in rows
        ]
