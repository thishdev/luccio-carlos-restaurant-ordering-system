"""Simple smoke tests for the restaurant system."""

from __future__ import annotations

import unittest

from .services import RestaurantSystem


class RestaurantSystemTests(unittest.TestCase):
    def setUp(self) -> None:
        self.system = RestaurantSystem()

    def test_booking_and_duplicate_rejection(self) -> None:
        self.system.book_table("early", 1, 2)
        with self.assertRaises(ValueError):
            self.system.book_table("early", 1, 1)

    def test_priority_queue_orders_steak_before_normal_items(self) -> None:
        self.system.book_table("early", 1, 1)
        self.system.add_items_to_diner("early", 1, 1, ["M1"])
        self.system.add_items_to_diner("early", 1, 1, ["M2"])
        first = self.system.process_next_kitchen_order()
        second = self.system.process_next_kitchen_order()
        self.assertIsNotNone(first)
        self.assertIsNotNone(second)
        self.assertEqual(first.item.name, "Steak Diane")
        self.assertEqual(second.item.name, "28 Day Aged Rib of Beef")

    def test_bill_prevents_duplicate_counting(self) -> None:
        self.system.book_table("late", 4, 1)
        self.system.add_items_to_diner("late", 4, 1, ["S1"])
        self.system.generate_table_bill("late", 4, "cash", 0.0)
        with self.assertRaises(ValueError):
            self.system.generate_table_bill("late", 4, "cash", 0.0)


if __name__ == "__main__":
    unittest.main()

