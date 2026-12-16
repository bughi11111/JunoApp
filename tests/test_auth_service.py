"""Tests for AuthService, UserRepository, and DatabaseManager."""

import tempfile
import unittest
from pathlib import Path

from app.core.database import DatabaseManager
from app.core.security import is_hashed_password
from app.repositories.user_repository import UserRepository
from app.services.auth_service import AuthService


class AuthServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = Path(self.tmp_dir.name) / "test.db"
        self.db = DatabaseManager(self.db_path)
        self.db.initialize()
        self.repo = UserRepository(self.db)
        self.auth = AuthService(self.repo)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_default_admin_seeded_and_hashed(self) -> None:
        admin = self.repo.get_by_username("admin")
        self.assertIsNotNone(admin)
        assert admin is not None
        self.assertTrue(is_hashed_password(admin.password_hash))

        res = self.auth.login("admin", "1234")
        self.assertTrue(res.success)
        self.assertEqual(self.auth.current_username, "admin")

    def test_register_and_duplicate_rejection(self) -> None:
        res = self.auth.register("elena", "wine2026")
        self.assertTrue(res.success)

        dup = self.auth.register("elena", "otherpass")
        self.assertFalse(dup.success)

        login_res = self.auth.login("elena", "wine2026")
        self.assertTrue(login_res.success)

    def test_legacy_plaintext_user_upgraded_on_login(self) -> None:
        self.repo.create("legacy_user", "plainpass")
        res = self.auth.login("legacy_user", "plainpass")
        self.assertTrue(res.success)

        upgraded = self.repo.get_by_username("legacy_user")
        assert upgraded is not None
        self.assertTrue(is_hashed_password(upgraded.password_hash))

    def test_invalid_inputs_rejected(self) -> None:
        self.assertFalse(self.auth.register("ab", "1234").success)
        self.assertFalse(self.auth.register("validuser", "12").success)
        self.assertFalse(self.auth.login("admin", "wrong").success)


if __name__ == "__main__":
    unittest.main()
