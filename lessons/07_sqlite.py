"""Session 9 — re-runnable SQLite with parameterized queries.

db_connection.py interpolates the table name, inserts the same primary key
every time, and leaves the connection open if INSERT fails.

Run twice:
    python3 lessons/07_sqlite.py
    python3 lessons/07_sqlite.py
"""

from __future__ import annotations

import sqlite3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from inventory import load_rows  # noqa: E402

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
DB_PATH = OUTPUT_DIR / "shop.db"


def connect(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    connection = sqlite3.connect(db_path)
    connection.row_factory = sqlite3.Row
    return connection


def create_schema(connection: sqlite3.Connection) -> None:
    connection.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            name TEXT PRIMARY KEY,
            category TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL
        )
        """
    )


def upsert_products(connection: sqlite3.Connection) -> None:
    rows = [
        (row["name"], row["category"], float(row["price"]), int(row["quantity"]))
        for row in load_rows()
    ]
    connection.executemany(
        """
        INSERT INTO products (name, category, price, quantity)
        VALUES (?, ?, ?, ?)
        ON CONFLICT(name) DO UPDATE SET
            category = excluded.category,
            price = excluded.price,
            quantity = excluded.quantity
        """,
        rows,
    )


def list_products(connection: sqlite3.Connection) -> list[sqlite3.Row]:
    cursor = connection.execute(
        "SELECT name, category, price, quantity FROM products ORDER BY name"
    )
    return list(cursor.fetchall())


def update_price(connection: sqlite3.Connection, name: str, price: float) -> None:
    # Values always go in as ? parameters. A name like O'Reilly stays data.
    connection.execute(
        "UPDATE products SET price = ? WHERE name = ?",
        (price, name),
    )


def main() -> None:
    # The connection context manager commits on success and rolls back on error.
    with connect() as connection:
        create_schema(connection)
        upsert_products(connection)
        update_price(connection, "tea", 3.25)
        for row in list_products(connection):
            print(
                f"{row['name']:8} {row['category']:8} "
                f"{row['price']:.2f} x {row['quantity']}"
            )
    print("database:", DB_PATH)


if __name__ == "__main__":
    main()
