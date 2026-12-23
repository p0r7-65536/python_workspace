"""Session 4 — Enum, dataclass, and a tiny class. Importing this file is silent.

enum_demo.py prints at import time. Keep demo output under main().
The types live in shop_types.py so other lessons can import them.

Run:
    python3 lessons/03_classes_dataclasses.py
"""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shop_types import Day, Inventory, Product, is_weekend  # noqa: E402


def main() -> None:
    print(Day.SATURDAY, "weekend?", is_weekend(Day.SATURDAY))
    print(Day.WEDNESDAY, "weekend?", is_weekend(Day.WEDNESDAY))

    cake = Product.from_row(
        {"name": "cake", "price": "12.5", "quantity": "4"}
    )
    stock = Inventory()
    stock.add(cake)
    stock.add(Product("tea", 3.0, 10))
    print("items:", stock.names())
    print("total value:", stock.total_value())


if __name__ == "__main__":
    main()
