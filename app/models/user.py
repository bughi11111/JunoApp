"""User domain model."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class User:
    """Authenticated user account."""

    id: int
    username: str
    password_hash: str
    created_at: str = ""
