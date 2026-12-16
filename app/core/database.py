"""SQLite database management, schema initialization, and legacy migration."""

from __future__ import annotations

import sqlite3
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterator

from app.core.security import hash_password, is_hashed_password


class DatabaseManager:
    """Thread-safe helper around SQLite connections and schema setup."""

    def __init__(self, db_path: Path, legacy_db_path: Path | None = None) -> None:
        self.db_path = Path(db_path)
        self.legacy_db_path = Path(legacy_db_path) if legacy_db_path else None

    @contextmanager
    def connection(self) -> Iterator[sqlite3.Connection]:
        """Yield a SQLite connection with row_factory enabled and automatic commit/close."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize(self) -> None:
        """Create required tables, migrate legacy users if present, and seed default admin."""
        with self.connection() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS reservations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL,
                    table_number INTEGER NOT NULL,
                    time_slot TEXT NOT NULL,
                    duration TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    UNIQUE(table_number, time_slot)
                )
                """
            )

        self._migrate_legacy_users()
        self._seed_default_admin()

    def _migrate_legacy_users(self) -> None:
        if not self.legacy_db_path or not self.legacy_db_path.exists():
            return

        with self.connection() as conn:
            existing_count = conn.execute("SELECT COUNT(*) FROM users").fetchone()[0]
            if existing_count > 0:
                return

        try:
            legacy_conn = sqlite3.connect(str(self.legacy_db_path))
            legacy_conn.row_factory = sqlite3.Row
            rows = legacy_conn.execute("SELECT username, password FROM useri").fetchall()
            legacy_conn.close()
        except sqlite3.Error:
            return

        now = datetime.now(timezone.utc).isoformat()
        with self.connection() as conn:
            for row in rows:
                stored_pw = row["password"]
                pw_hash = stored_pw if is_hashed_password(stored_pw) else hash_password(stored_pw)
                conn.execute(
                    "INSERT OR IGNORE INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                    (row["username"], pw_hash, now),
                )

    def _seed_default_admin(self) -> None:
        with self.connection() as conn:
            row = conn.execute("SELECT id FROM users WHERE username = ?", ("admin",)).fetchone()
            if row is None:
                now = datetime.now(timezone.utc).isoformat()
                conn.execute(
                    "INSERT INTO users (username, password_hash, created_at) VALUES (?, ?, ?)",
                    ("admin", hash_password("1234"), now),
                )
