"""Shared types for the lessons. Safe to import: this file prints nothing.

03_classes_dataclasses.py is a numbered lesson script, so other files import
from here instead of from that filename.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Day(Enum):
    MONDAY = 1
    TUESDAY = 2
    WEDNESDAY = 3
    THURSDAY = 4
    FRIDAY = 5
    SATURDAY = 6
    SUNDAY = 7


def is_weekend(day: Day) -> bool:
    return day in (Day.SATURDAY, Day.SUNDAY)


@dataclass
class Product:
    """A dataclass writes __init__ and __repr__ for you."""

    name: str
    price: float
    quantity: int

    def line_total(self) -> float:
        return self.price * self.quantity

    @classmethod
    def from_row(cls, row: dict[str, str]) -> Product:
        return cls(
            name=row["name"],
            price=float(row["price"]),
            quantity=int(row["quantity"]),
        )


class Inventory:
    """A regular class is useful when the object owns a changing collection."""

    def __init__(self) -> None:
        self._items: list[Product] = []

    def add(self, product: Product) -> None:
        if product.quantity < 0:
            raise ValueError("quantity cannot be negative")
        self._items.append(product)

    def total_value(self) -> float:
        return sum(item.line_total() for item in self._items)

    def names(self) -> list[str]:
        return [item.name for item in self._items]
