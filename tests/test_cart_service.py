"""Tests for CartService quantity management and observer notifications."""

import unittest

from app.models.menu_item import MenuItem
from app.services.cart_service import CartService


class CartServiceTests(unittest.TestCase):
    def setUp(self) -> None:
        self.cart = CartService()
        self.wine = MenuItem("w1", "WINES", "Vin Alb", 28, "RON", "150ml")
        self.cheese = MenuItem("f1", "FOOD", "Platou", 58, "RON", "Branzeturi")

    def test_add_increment_decrement_and_totals(self) -> None:
        events: list[int] = []
        self.cart.subscribe(lambda: events.append(self.cart.total_count))

        self.cart.add_item(self.wine)
        self.cart.add_item(self.wine)
        self.cart.add_item(self.cheese)

        self.assertEqual(self.cart.total_count, 3)
        self.assertEqual(self.cart.total_amount, 28 * 2 + 58)
        self.assertEqual(events, [1, 2, 3])

        self.cart.decrement("w1")
        self.assertEqual(self.cart.total_count, 2)
        self.assertEqual(self.cart.total_amount, 28 + 58)

        self.cart.decrement("w1")
        self.assertEqual(self.cart.total_count, 1)
        self.assertEqual(self.cart.total_amount, 58)

        self.cart.clear()
        self.assertTrue(self.cart.is_empty)
        self.assertEqual(self.cart.total_amount, 0)


if __name__ == "__main__":
    unittest.main()
