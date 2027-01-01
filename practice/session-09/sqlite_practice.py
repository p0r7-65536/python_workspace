"""Session 9 practice: SQLite with parameterized SQL and a connection context manager.

Read db_connection.py first. That demo interpolates the table name, inserts
id=1 on every run, and leaves the connection open if execute fails.

This script:
- creates a products table (REAL prices, unique names)
- inserts several rows with ? placeholders and INSERT OR IGNORE
- queries by name, including a name that contains a quote
- updates a price and prints the rows
- allow-lists the table name, because identifiers cannot be bound as ?

Run twice from the repo root:
    python3 practice/session-09/sqlite_practice.py
    python3 practice/session-09/sqlite_practice.py
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "products.db"
TABLE_NAME = "products"
ALLOWED_TABLES = frozenset({TABLE_NAME})

SEED_PRODUCTS = (
    ("notebook", "paper", 4.50),
    ("pencil", "stationery", 0.80),
    ("O'Reilly mug", "kitchen", 12.00),
)


def quoted_table(name: str) -> str:
    """Return a safe table identifier. Values use ?; table names cannot."""
    if name not in ALLOWED_TABLES:
        raise ValueError(f"unknown table: {name!r}")
    return name


@contextmanager
def connect(db_path: Path = DB_PATH) -> Iterator[sqlite3.Connection]:
    """Open a connection, commit or roll back, then always close it.

    sqlite3.Connection as a context manager commits on success and rolls
    back on error. It does not close the connection, so this wrapper does.
    """
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    try:
        with connection:
            yield connection
    finally:
        connection.close()


def create_products_table(connection: sqlite3.Connection, table: str = TABLE_NAME) -> None:
    table = quoted_table(table)
    connection.execute(
        f"""
        CREATE TABLE IF NOT EXISTS {table} (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            category TEXT NOT NULL,
            price REAL NOT NULL
        )
        """
    )


def insert_products(
    connection: sqlite3.Connection,
    rows: tuple[tuple[str, str, float], ...] = SEED_PRODUCTS,
    table: str = TABLE_NAME,
) -> None:
    table = quoted_table(table)
    connection.executemany(
        f"INSERT OR IGNORE INTO {table} (name, category, price) VALUES (?, ?, ?)",
        rows,
    )


def find_by_name(
    connection: sqlite3.Connection,
    name: str,
    table: str = TABLE_NAME,
) -> sqlite3.Row | None:
    table = quoted_table(table)
    cursor = connection.execute(
        f"SELECT id, name, category, price FROM {table} WHERE name = ?",
        (name,),
    )
    return cursor.fetchone()


def update_price(
    connection: sqlite3.Connection,
    name: str,
    price: float,
    table: str = TABLE_NAME,
) -> int:
    table = quoted_table(table)
    cursor = connection.execute(
        f"UPDATE {table} SET price = ? WHERE name = ?",
        (price, name),
    )
    return cursor.rowcount


def list_products(
    connection: sqlite3.Connection,
    table: str = TABLE_NAME,
) -> list[sqlite3.Row]:
    table = quoted_table(table)
    cursor = connection.execute(
        f"SELECT id, name, category, price FROM {table} ORDER BY name"
    )
    return list(cursor.fetchall())


def print_row(label: str, row: sqlite3.Row | None) -> None:
    if row is None:
        print(f"{label}: (no row)")
        return
    print(f"{label}: {row['name']}  {row['category']}  {row['price']:.2f}")


def main() -> None:
    with connect() as connection:
        create_products_table(connection)
        insert_products(connection)

        quoted_name = "O'Reilly mug"
        found = find_by_name(connection, quoted_name)
        print_row("query by name with a quote", found)

        updated = update_price(connection, "notebook", 3.95)
        print(f"updated notebook rows: {updated}")
        print_row("notebook after update", find_by_name(connection, "notebook"))

        print("all products:")
        for row in list_products(connection):
            print(f"  {row['id']:2}  {row['name']:16}  {row['category']:12}  {row['price']:.2f}")

    print("database:", DB_PATH)


if __name__ == "__main__":
    main()
