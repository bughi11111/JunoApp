"""Password hashing and verification utilities using PBKDF2-HMAC-SHA256."""

from __future__ import annotations

import hashlib
import hmac
import os

_ALGORITHM = "pbkdf2_sha256"
_ITERATIONS = 120_000


def hash_password(password: str, salt: bytes | None = None) -> str:
    """Hash a plaintext password with a random salt."""
    if salt is None:
        salt = os.urandom(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _ITERATIONS)
    return f"{_ALGORITHM}${_ITERATIONS}${salt.hex()}${digest.hex()}"


def is_hashed_password(stored: str) -> bool:
    """Check whether the stored credential uses the PBKDF2 format."""
    parts = stored.split("$")
    return len(parts) == 4 and parts[0] == _ALGORITHM


def verify_password(password: str, stored: str) -> bool:
    """Verify a password against a PBKDF2 hash (or legacy plaintext for migration)."""
    if not stored:
        return False

    if is_hashed_password(stored):
        _, iterations_str, salt_hex, hash_hex = stored.split("$")
        try:
            iterations = int(iterations_str)
            salt = bytes.fromhex(salt_hex)
            expected = bytes.fromhex(hash_hex)
        except ValueError:
            return False
        actual = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, iterations)
        return hmac.compare_digest(actual, expected)

    # Legacy plaintext fallback so migrated accounts still work once before re-hashing
    return hmac.compare_digest(password.encode("utf-8"), stored.encode("utf-8"))
