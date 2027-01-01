"""Session 12 — pytest checks for the total-value function.

From the repo root:
    python3 -m pytest practice/session-12 -v
"""

from __future__ import annotations

from inventory import Product, load_products, total_value


def test_total_value_matches_hand_calculation() -> None:
    products = [
        Product("cake", 12.5, 4),
        Product("tea", 3.0, 10),
    ]
    # 12.5 * 4 + 3.0 * 10 = 50 + 30
    assert total_value(products) == 80.0


def test_total_value_of_empty_inventory_is_zero() -> None:
    assert total_value([]) == 0.0


def test_total_value_uses_line_totals() -> None:
    products = [
        Product("mug", 8.0, 6),
        Product("cookie", 2.5, 20),
    ]
    expected = sum(product.line_total() for product in products)
    assert total_value(products) == expected
    assert total_value(products) == 98.0


def test_total_value_from_sample_csv() -> None:
    products = load_products()
    # cake 50 + tea 30 + mug 48 + cookie 50 + O'Reilly mug 24
    assert total_value(products) == 202.0
