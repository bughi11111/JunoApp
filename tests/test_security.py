"""Tests for PBKDF2 password hashing and verification."""

import unittest

from app.core.security import hash_password, is_hashed_password, verify_password


class SecurityTests(unittest.TestCase):
    def test_hash_and_verify_roundtrip(self) -> None:
        hashed = hash_password("secret123")
        self.assertTrue(is_hashed_password(hashed))
        self.assertTrue(verify_password("secret123", hashed))
        self.assertFalse(verify_password("wrong", hashed))

    def test_unique_salts_produce_distinct_hashes(self) -> None:
        h1 = hash_password("same")
        h2 = hash_password("same")
        self.assertNotEqual(h1, h2)

    def test_legacy_plaintext_verification(self) -> None:
        self.assertFalse(is_hashed_password("1234"))
        self.assertTrue(verify_password("1234", "1234"))
        self.assertFalse(verify_password("9999", "1234"))


if __name__ == "__main__":
    unittest.main()
