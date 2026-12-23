"""Shared helpers for the CLI, SQLite, and pytest lessons.

Importing this module does not print or touch the disk.
"""

from __future__ import annotations

import csv
from pathlib import Path

from shop_types import Product

DATA_CSV = Path(__file__).resolve().parent / "data" / "shop.csv"


def load_products(csv_path: Path = DATA_CSV) -> list[Product]:
    """Read shop.csv into Product objects. The header row is required."""
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path} has no header")
        return [Product.from_row(row) for row in reader]


def load_rows(csv_path: Path = DATA_CSV) -> list[dict[str, str]]:
    """Return the raw CSV rows, including category."""
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path} has no header")
        return list(reader)


def total_value(products: list[Product]) -> float:
    return sum(product.line_total() for product in products)


def find_product(products: list[Product], name: str) -> Product:
    wanted = name.strip().lower()
    for product in products:
        if product.name.lower() == wanted:
            return product
    raise KeyError(name)
