"""Custom data structures used by the restaurant system."""

from __future__ import annotations

import heapq
from collections import deque
from typing import Deque, List, Optional, Tuple

from .models import KitchenOrder


class KitchenQueue:
    """Priority queue for special main courses and FIFO queue for all other items."""

    def __init__(self) -> None:
        self._priority_queue: List[Tuple[int, int, KitchenOrder]] = []
        self._normal_queue: Deque[KitchenOrder] = deque()
        self._sequence = 0

    def allocate_sequence(self) -> int:
        """Return the next monotonically increasing sequence number."""

        self._sequence += 1
        return self._sequence

    def add_order(self, order: KitchenOrder) -> None:
        """Add an order using a priority queue for Steak Diane / Lobster."""

        if order.item.kitchen_priority:
            heapq.heappush(self._priority_queue, (0, order.sequence, order))
        else:
            self._normal_queue.append(order)

    def next_order(self) -> Optional[KitchenOrder]:
        """Return the next kitchen order, prioritising special dishes first."""

        if self._priority_queue:
            return heapq.heappop(self._priority_queue)[2]
        if self._normal_queue:
            return self._normal_queue.popleft()
        return None

    def has_orders(self) -> bool:
        return bool(self._priority_queue or self._normal_queue)

    def snapshot(self) -> dict:
        """Return a display-friendly copy of the current queue state."""

        priority_orders = [entry[2] for entry in sorted(self._priority_queue)]
        normal_orders = list(self._normal_queue)
        return {"priority": priority_orders, "normal": normal_orders}

    def clear(self) -> None:
        self._priority_queue.clear()
        self._normal_queue.clear()
        self._sequence = 0
