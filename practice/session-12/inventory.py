"""Session 12 inventory helpers: CSV in, SQLite store, total value.

Importing this module does not print, write a database, or configure logging.
"""

from __future__ import annotations

import csv
import sqlite3
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path

SESSION_DIR = Path(__file__).resolve().parent
DEFAULT_CSV = SESSION_DIR / "data" / "shop.csv"
DEFAULT_DB = SESSION_DIR / "output" / "inventory.db"

TABLE_NAME = "products"
ALLOWED_TABLES = frozenset({TABLE_NAME})


@dataclass(frozen=True)
class Product:
    name: str
    price: float
    quantity: int
    category: str = ""

    def line_total(self) -> float:
        """Return price times quantity."""
        return self.price * self.quantity

    @classmethod
    def from_row(cls, row: dict[str, str]) -> Product:
        """Build a product from a CSV or SQLite mapping."""
        name = str(row.get("name", "")).strip()
        if not name:
            raise ValueError("product name is required")
        try:
            price = float(row["price"])
            quantity = int(row["quantity"])
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError(f"invalid product row: {row!r}") from exc
        if price < 0:
            raise ValueError(f"price cannot be negative: {price}")
        if quantity < 0:
            raise ValueError(f"quantity cannot be negative: {quantity}")
        category = str(row.get("category", "")).strip()
        return cls(name=name, price=price, quantity=quantity, category=category)


def total_value(products: Sequence[Product]) -> float:
    """Return the sum of each product's line total."""
    return sum(product.line_total() for product in products)


def load_products(csv_path: Path = DEFAULT_CSV) -> list[Product]:
    """Read a UTF-8 CSV into Product objects. The header row is required."""
    with csv_path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError(f"{csv_path} has no header")
        required = {"name", "price", "quantity"}
        missing = required.difference(reader.fieldnames)
        if missing:
            raise ValueError(
                f"{csv_path} is missing columns: {', '.join(sorted(missing))}"
            )
        return [Product.from_row(row) for row in reader]


def quoted_table(name: str) -> str:
    """Return a safe table identifier. Values use ?; table names cannot."""
    if name not in ALLOWED_TABLES:
        raise ValueError(f"unknown table: {name!r}")
    return name


@contextmanager
def connect(db_path: Path = DEFAULT_DB) -> Iterator[sqlite3.Connection]:
    """Open SQLite, commit or roll back, then always close the connection."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def create_schema(connection: sqlite3.Connection, table: str = TABLE_NAME) -> None:
    table = quoted_table(table)
    connection.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {table} (
            name TEXT PRIMARY KEY,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
        """
    )


def store_products(
    connection: sqlite3.Connection,
    products: Sequence[Product],
    table: str = TABLE_NAME,
) -> int:
    """Insert or replace products with parameterized SQL. Returns the row count."""
    table = quoted_table(table)
    rows = [
        (product.name, product.category, product.price, product.quantity)
        for product in products
    ]
    connection.executemany(
        f"""
        INSERT INTO {table} (name, category, price, quantity)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(name) DO UPDATE SET
            category = excluded.category,
            price = excluded.price,
            quantity = excluded.quantity
        """,
        rows,
    )
    return len(rows)


def list_products(
    connection: sqlite3.Connection,
    table: str = TABLE_NAME,
) -> list[Product]:
    table = quoted_table(table)
    cursor = connection.execute(
        f"SELECT name, category, price, quantity FROM {table} ORDER BY name"
    )
    return [
        Product(
            name=row["name"],
            category=row["category"],
            price=float(row["price"]),
            quantity=int(row["quantity"]),
        )
        for row in cursor.fetchall()
    ]


def find_product(
    connection: sqlite3.Connection,
    name: str,
    table: str = TABLE_NAME,
) -> Product | None:
    """Look up one product by name. The name is bound as a ? parameter."""
    table = quoted_table(table)
    cursor = connection.execute(
        f"SELECT name, category, price, quantity FROM {table} WHERE name = ?",
        (name,),
    )
    row = cursor.fetchone()
    if row is None:
        return None
    return Product(
        name=row["name"],
        category=row["category"],
        price=float(row["price"]),
        quantity=int(row["quantity"]),
    )
