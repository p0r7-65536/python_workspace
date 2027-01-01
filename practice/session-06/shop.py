"""Copied session 4 classes used by the session 6 tests.

Source: cursor/session-04-modules-classes-8148 practice/session-04/shop.py
Demo prints stay on that branch.
"""

from dataclasses import dataclass
from enum import Enum


class Day(Enum):
    SUNDAY = 1
    MONDAY = 2
    TUESDAY = 3
    WEDNESDAY = 4
    THURSDAY = 5
    FRIDAY = 6
    SATURDAY = 7


def is_weekend(day: Day) -> bool:
    """Return True when day is Saturday or Sunday."""
    return day in (Day.SATURDAY, Day.SUNDAY)


@dataclass
class Product:
    name: str
    price: float
    quantity: int

    def line_total(self) -> float:
        return self.price * self.quantity

    @classmethod
    def from_row(cls, row: list[str] | tuple[str, ...]) -> "Product":
        name, price, quantity = row
        return cls(name=name, price=float(price), quantity=int(quantity))


class Store:
    """A small class with __init__ and instance methods."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.products: list[Product] = []

    def add_product(self, product: Product) -> None:
        self.products.append(product)

    def inventory_value(self) -> float:
        return sum(product.line_total() for product in self.products)
