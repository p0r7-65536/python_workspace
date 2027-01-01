"""Tests for copied session 4 classes and helpers."""

from shop import Day, Product, Store, is_weekend


def test_is_weekend_for_saturday_and_wednesday():
    assert is_weekend(Day.SATURDAY) is True
    assert is_weekend(Day.SUNDAY) is True
    assert is_weekend(Day.WEDNESDAY) is False


def test_product_from_row_and_line_total():
    apple = Product.from_row(["apple", "1.50", "4"])
    assert apple.name == "apple"
    assert apple.price == 1.50
    assert apple.quantity == 4
    assert apple.line_total() == 6.0


def test_store_inventory_value():
    store = Store("Corner Market")
    store.add_product(Product.from_row(["apple", "1.50", "4"]))
    store.add_product(Product(name="bread", price=2.25, quantity=2))
    assert store.inventory_value() == 10.5
