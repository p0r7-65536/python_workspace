"""Tests for copied session 5 CLI helpers."""

import pytest

from add_cli import format_number, parse_number


def test_parse_number_accepts_int_and_float_text():
    assert parse_number("3") == 3.0
    assert parse_number("2.5") == 2.5


def test_parse_number_rejects_non_numeric_text():
    with pytest.raises(ValueError, match="not a number"):
        parse_number("nope")


def test_format_number_drops_trailing_zero_on_whole_values():
    assert format_number(4.0) == "4"
    assert format_number(2.5) == "2.5"
