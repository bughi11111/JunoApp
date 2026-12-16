"""SQLite repository for user accounts."""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone

from app.core.database import DatabaseManager
from app.models.user import User


class DuplicateUserError(Exception):
    """Raised when attempting to register an already-taken username."""


class UserRepository:
    """Handles persistence of user credentials."""

    def __init__(self, db: DatabaseManager) -> None:
        self._db = db

    def get_by_username(self, username: str) -> User | None:
        """Fetch a user by exact username."""
        with self._db.connection() as conn:
            row = conn.execute(
                "SELECT id, username, password_hash, created_at FROM users WHERE username = ?",
                (username,),
            ).fetchone()
        if row is None:
            return None
        return User(
            id=row["id"],
            username=row["username"],
            password_hash=row["password_hash"],
            created_at=row["created_at"],
        )

    def create(self, username: str, password_hash: str) -> User:
        """Persist a new user account."""
        now = datetime.now(timezone.utc).isoformat()
        try:
            with self._db.connection() as conn:
                cursor = conn.execute(
                    "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                    (username, password_hash, now),
                )
                user_id = cursor.lastrowid
        except sqlite3.IntegrityError as exc:
            raise DuplicateUserError(f"Username '{username}' already exists") from exc

        return User(id=int(user_id or 0), username=username, password_hash=password_hash, created_at=now)

    def update_password_hash(self, user_id: int, new_hash: str) -> None:
        """Upgrade a user's stored password hash."""
        with self._db.connection() as conn:
            conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (new_hash, user_id))
