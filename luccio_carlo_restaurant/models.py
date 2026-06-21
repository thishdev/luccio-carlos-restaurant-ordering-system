"""Core data models for the restaurant system."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass(frozen=True)
class MenuItem:
    """Represents one item on the restaurant menu."""

    code: str
    name: str
    category: str
    price: float
    kitchen_priority: bool = False


@dataclass
class Diner:
    """Stores the items selected by one diner."""

    diner_number: int
    items: List[MenuItem] = field(default_factory=list)

    def add_item(self, item: MenuItem) -> None:
        self.items.append(item)

    def subtotal(self) -> float:
        return round(sum(item.price for item in self.items), 2)


@dataclass
class KitchenOrder:
    """Represents a single kitchen order item."""

    sequence: int
    table_number: int
    session: str
    diner_number: int
    item: MenuItem

    def display_label(self) -> str:
        return f"{self.item.name} - Table {self.table_number} - Diner {self.diner_number}"


@dataclass
class BillResult:
    """Final bill for a table session."""

    session: str
    table_number: int
    diner_breakdown: List[str]
    table_subtotal: float
    payment_method: str
    credit_card_charge: float
    tip_amount: float
    final_total: float


@dataclass
class TableBooking:
    """A fixed table booked for one session."""

    session: str
    table_number: int
    diner_count: int
    diners: List[Diner] = field(default_factory=list)
    billed: bool = False
    bill_result: Optional[BillResult] = None

    def __post_init__(self) -> None:
        if not self.diners:
            self.diners = [Diner(index + 1) for index in range(self.diner_count)]

