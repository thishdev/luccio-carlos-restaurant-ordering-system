"""Restaurant business logic and CLI-facing service methods."""

from __future__ import annotations

from collections import Counter
from dataclasses import asdict
from typing import Dict, Iterable, List, Optional, Tuple

from .data_structures import KitchenQueue
from .menu_data import (
    PAYMENT_METHODS,
    SESSION_LABELS,
    SESSIONS,
    TABLE_NUMBERS,
    build_menu_catalog,
    flatten_menu,
)
from .models import BillResult, Diner, KitchenOrder, MenuItem, TableBooking


class RestaurantSystem:
    """In-memory restaurant system that tracks bookings, orders and reports."""

    def __init__(self) -> None:
        self.menu_catalog = build_menu_catalog()
        self.menu = flatten_menu(self.menu_catalog)
        self.bookings: Dict[str, Dict[int, TableBooking]] = {
            session: {table_number: None for table_number in TABLE_NUMBERS}
            for session in SESSIONS
        }
        self.kitchen_queue = KitchenQueue()
        self.popularity = {
            "starter": Counter(),
            "main course": Counter(),
            "dessert": Counter(),
        }
        self.processed_orders: List[KitchenOrder] = []
        self._reports: List[BillResult] = []

    def reset(self) -> None:
        self.__init__()

    def validate_session(self, session: str) -> str:
        session_normalised = session.strip().lower()
        if session_normalised not in SESSIONS:
            raise ValueError("Invalid session name. Use 'early' or 'late'.")
        return session_normalised

    def validate_table_number(self, table_number: int) -> int:
        if table_number not in TABLE_NUMBERS:
            raise ValueError("Invalid table number. Use Table 1 to Table 5.")
        return table_number

    def validate_diner_count(self, diner_count: int) -> int:
        if diner_count < 1:
            raise ValueError("Diner count cannot be less than 1.")
        if diner_count > 8:
            raise ValueError("Diner count cannot be greater than 8.")
        return diner_count

    def validate_payment_method(self, payment_method: str) -> str:
        method = payment_method.strip().lower()
        if method not in PAYMENT_METHODS:
            raise ValueError("Invalid payment method. Use cash or credit card.")
        return method

    def get_booking(self, session: str, table_number: int) -> Optional[TableBooking]:
        session = self.validate_session(session)
        table_number = self.validate_table_number(table_number)
        return self.bookings[session][table_number]

    def view_table_availability(self, session: str) -> List[str]:
        session = self.validate_session(session)
        lines = [f"Table Availability - {SESSION_LABELS[session]}"]
        for table_number in TABLE_NUMBERS:
            status = "Booked" if self.bookings[session][table_number] else "Free"
            lines.append(f"Table {table_number}: {status}")
        return lines

    def book_table(self, session: str, table_number: int, diner_count: int) -> TableBooking:
        session = self.validate_session(session)
        table_number = self.validate_table_number(table_number)
        diner_count = self.validate_diner_count(diner_count)
        if self.bookings[session][table_number] is not None:
            raise ValueError("Duplicate booking rejected: the table is already booked for this session.")
        booking = TableBooking(session=session, table_number=table_number, diner_count=diner_count)
        self.bookings[session][table_number] = booking
        return booking

    def _ensure_booking(self, session: str, table_number: int) -> TableBooking:
        booking = self.get_booking(session, table_number)
        if booking is None:
            raise ValueError("Cannot add an order to an unbooked table.")
        return booking

    def _find_diner(self, booking: TableBooking, diner_number: int) -> Diner:
        if diner_number < 1 or diner_number > len(booking.diners):
            raise ValueError("Invalid diner number for this table booking.")
        return booking.diners[diner_number - 1]

    def _parse_codes(self, codes: Iterable[str]) -> List[str]:
        parsed = [code.strip().upper() for code in codes if code.strip()]
        if not parsed:
            raise ValueError("At least one menu item code must be provided.")
        return parsed

    def _lookup_item(self, code: str) -> MenuItem:
        if code not in self.menu:
            raise ValueError(f"Invalid menu item code: {code}")
        return self.menu[code]

    def add_items_to_diner(
        self,
        session: str,
        table_number: int,
        diner_number: int,
        codes: Iterable[str],
    ) -> List[MenuItem]:
        booking = self._ensure_booking(session, table_number)
        diner = self._find_diner(booking, diner_number)
        item_codes = self._parse_codes(codes)
        added_items: List[MenuItem] = []
        for code in item_codes:
            item = self._lookup_item(code)
            diner.add_item(item)
            added_items.append(item)
            if item.category != "beverage":
                self._queue_kitchen_order(booking, diner, item)
            if item.category in self.popularity:
                self.popularity[item.category][item.name] += 1
        return added_items

    def _queue_kitchen_order(self, booking: TableBooking, diner: Diner, item: MenuItem) -> None:
        order = KitchenOrder(
            sequence=self.kitchen_queue.allocate_sequence(),
            table_number=booking.table_number,
            session=booking.session,
            diner_number=diner.diner_number,
            item=item,
        )
        self.kitchen_queue.add_order(order)

    def kitchen_queue_view(self) -> List[str]:
        snapshot = self.kitchen_queue.snapshot()
        lines = ["Kitchen Queue"]
        lines.append("")
        lines.append("Priority Orders:")
        if snapshot["priority"]:
            for index, order in enumerate(snapshot["priority"], start=1):
                lines.append(f"{index}. {order.display_label()}")
        else:
            lines.append("None")
        lines.append("")
        lines.append("Normal FIFO Orders:")
        if snapshot["normal"]:
            for index, order in enumerate(snapshot["normal"], start=1):
                lines.append(f"{index}. {order.display_label()}")
        else:
            lines.append("None")
        return lines

    def process_next_kitchen_order(self) -> Optional[KitchenOrder]:
        order = self.kitchen_queue.next_order()
        if order is not None:
            self.processed_orders.append(order)
        return order

    def _format_money(self, amount: float) -> str:
        return f"\u00A3{amount:.2f}"

    def generate_table_bill(
        self,
        session: str,
        table_number: int,
        payment_method: str,
        tip_amount: float,
    ) -> BillResult:
        booking = self._ensure_booking(session, table_number)
        if booking.billed:
            raise ValueError("This table/session has already been billed. Duplicate income counting is prevented.")

        payment_method = self.validate_payment_method(payment_method)
        if tip_amount < 0:
            raise ValueError("Tip cannot be negative.")

        diner_lines: List[str] = []
        table_subtotal = 0.0
        for diner in booking.diners:
            diner_lines.append(f"Diner {diner.diner_number}:")
            for item in diner.items:
                diner_lines.append(f"- {item.name}: {self._format_money(item.price)}")
            diner_subtotal = diner.subtotal()
            diner_lines.append(f"Subtotal: {self._format_money(diner_subtotal)}")
            diner_lines.append("")
            table_subtotal += diner_subtotal

        credit_card_charge = round(table_subtotal * 0.10, 2) if payment_method == "credit card" else 0.0
        final_total = round(table_subtotal + credit_card_charge + tip_amount, 2)
        bill = BillResult(
            session=booking.session,
            table_number=booking.table_number,
            diner_breakdown=diner_lines,
            table_subtotal=round(table_subtotal, 2),
            payment_method=payment_method.title(),
            credit_card_charge=credit_card_charge,
            tip_amount=round(tip_amount, 2),
            final_total=final_total,
        )
        booking.billed = True
        booking.bill_result = bill
        self._reports.append(bill)
        return bill

    def table_bill_view(self, session: str, table_number: int) -> List[str]:
        booking = self._ensure_booking(session, table_number)
        if not booking.bill_result:
            raise ValueError("No bill has been generated for this table yet.")
        bill = booking.bill_result
        lines = [f"Bill for Table {bill.table_number} - {SESSION_LABELS[bill.session]}"]
        lines.append("")
        lines.extend(bill.diner_breakdown)
        lines.append(f"Table subtotal: {self._format_money(bill.table_subtotal)}")
        lines.append(f"Payment method: {bill.payment_method}")
        if bill.credit_card_charge:
            lines.append(f"Credit card charge 10%: {self._format_money(bill.credit_card_charge)}")
        lines.append(f"Voluntary tip: {self._format_money(bill.tip_amount)}")
        lines.append(f"Final table total: {self._format_money(bill.final_total)}")
        return lines

    def generate_evening_report(self) -> List[str]:
        lines = ["End-of-Evening Report", ""]
        if not self._reports:
            lines.append("No tables have been billed yet.")
            return lines

        overall_income = round(sum(report.final_total for report in self._reports), 2)
        total_tips = round(sum(report.tip_amount for report in self._reports), 2)
        highest_spend = max(self._reports, key=lambda report: report.final_total)
        lines.append(f"Overall final total income: {self._format_money(overall_income)}")
        lines.append(
            "Table that spent the most: "
            f"Table {highest_spend.table_number} - {SESSION_LABELS[highest_spend.session]} "
            f"({self._format_money(highest_spend.final_total)})"
        )
        lines.append(f"Total tips collected: {self._format_money(total_tips)}")
        lines.append("")
        lines.append("Popularity ranking")
        for category in ("starter", "main course", "dessert"):
            lines.append(f"{category.title()}s:")
            ranking = sorted(self.popularity[category].items(), key=lambda item: (-item[1], item[0]))
            if not ranking:
                lines.append("None")
                continue
            for index, (name, count) in enumerate(ranking, start=1):
                lines.append(f"{index}. {name} - {count}")
            lines.append("")
        return lines

    def _sample_order(
        self, session: str, table_number: int, diner_number: int, codes: List[str]
    ) -> None:
        self.add_items_to_diner(session, table_number, diner_number, codes)

    def run_demo_scenario(self) -> List[str]:
        """Create a ready-made scenario that demonstrates all main features."""

        self.reset()

        self.book_table("early", 1, 2)
        self.book_table("early", 2, 1)
        self.book_table("late", 4, 3)
        self.book_table("late", 5, 2)

        self._sample_order("early", 1, 1, ["S1", "M1", "C1"])
        self._sample_order("early", 1, 2, ["D4", "B1"])
        self._sample_order("early", 2, 1, ["S3", "M2", "B5", "C1"])
        self._sample_order("late", 4, 1, ["S5", "M5"])
        self._sample_order("late", 4, 2, ["M3", "D1", "B7"])
        self._sample_order("late", 4, 3, ["D5", "B2"])
        self._sample_order("late", 5, 1, ["S2", "M4", "D2", "B8"])
        self._sample_order("late", 5, 2, ["M6", "C1", "B3"])

        self.generate_table_bill("early", 1, "cash", 5.0)
        self.generate_table_bill("early", 2, "credit card", 8.0)
        self.generate_table_bill("late", 4, "cash", 10.0)
        self.generate_table_bill("late", 5, "credit card", 12.5)

        lines = ["Demo scenario loaded.", ""]
        lines.extend(self.view_table_availability("early"))
        lines.append("")
        lines.extend(self.view_table_availability("late"))
        lines.append("")
        lines.extend(self.kitchen_queue_view())
        lines.append("")
        lines.extend(self.generate_evening_report())
        return lines
