"""Session 6 — pytest checks for the inventory helpers.

From the repo root:
    python3 -m pytest lessons/test_inventory.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

LESSON_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(LESSON_DIR))

from inventory import find_product, load_products, total_value  # noqa: E402
from shop_types import Product  # noqa: E402


def test_load_products_reads_sample_csv() -> None:
    products = load_products()
    names = [product.name for product in products]
    assert names == ["cake", "tea", "mug", "cookie"]


def test_total_value_matches_hand_calculation() -> None:
    products = [
        Product("cake", 12.5, 4),
        Product("tea", 3.0, 10),
    ]
    assert total_value(products) == 80.0


def test_find_product_is_case_insensitive() -> None:
    products = load_products()
    found = find_product(products, "Cake")
    assert found.quantity == 4


def test_find_product_missing_name_raises() -> None:
    with pytest.raises(KeyError):
        find_product(load_products(), "missing")


def test_line_total() -> None:
    assert Product("mug", 8.0, 6).line_total() == 48.0
