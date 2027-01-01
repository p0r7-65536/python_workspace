"""Session 4 practice: modules, classes, Enum, and dataclasses.

Importing this module defines Day, is_weekend, Store, and Product.
Demo prints run only when the file is executed as a script.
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


def main() -> None:
    print(Day.MONDAY)
    print(Day.MONDAY.name)
    print(Day.MONDAY.value)
    print(is_weekend(Day.SATURDAY))
    print(is_weekend(Day.WEDNESDAY))

    apple = Product.from_row(["apple", "1.50", "4"])
    bread = Product(name="bread", price=2.25, quantity=2)
    print(apple)
    print(f"{apple.line_total():.2f}")
    print(f"{bread.line_total():.2f}")

    store = Store("Corner Market")
    store.add_product(apple)
    store.add_product(bread)
    print(store.name)
    print(f"{store.inventory_value():.2f}")


if __name__ == "__main__":
    main()
