"""Import Day, Store, and Product from shop without running shop's demo prints."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from shop import Day, Product, Store, is_weekend


def main() -> None:
    print("imported shop")
    print(is_weekend(Day.FRIDAY))
    print(is_weekend(Day.SUNDAY))

    milk = Product.from_row(("milk", "3.20", "3"))
    eggs = Product(name="eggs", price=4.00, quantity=1)
    print(f"{milk.line_total():.2f}")
    print(f"{eggs.line_total():.2f}")

    store = Store("Harbor Shop")
    store.add_product(milk)
    store.add_product(eggs)
    print(store.name)
    print(f"{store.inventory_value():.2f}")


if __name__ == "__main__":
    main()
