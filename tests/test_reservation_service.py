"""Tests for ReservationService and ReservationRepository."""

import tempfile
import unittest
from pathlib import Path

from app.core.database import DatabaseManager
from app.repositories.reservation_repository import ReservationRepository
from app.services.reservation_service import ReservationService


class ReservationServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db = DatabaseManager(Path(self.tmp_dir.name) / "res.db")
        self.db.initialize()
        self.repo = ReservationRepository(self.db)
        self.service = ReservationService(self.repo, table_count=10)

    def tearDown(self) -> None:
        self.tmp_dir.cleanup()

    def test_book_tables_and_prevent_double_booking(self) -> None:
        res1 = self.service.book_tables("admin", [2, 3], "19:00", "2 HOURS")
        self.assertTrue(res1.success)
        self.assertEqual(self.service.active_table_label, "Tables 2, 3")
        self.assertEqual(self.service.get_reserved_tables("19:00"), {2, 3})
        self.assertEqual(self.service.get_reserved_tables("20:00"), set())

        # Same slot, overlapping table -> rejected
        res2 = self.service.book_tables("guest", [3], "19:00", "1 HOUR")
        self.assertFalse(res2.success)

        # Different slot, same table -> allowed
        res3 = self.service.book_tables("guest", [3], "20:00", "1 HOUR")
        self.assertTrue(res3.success)


if __name__ == "__main__":
    unittest.main()
