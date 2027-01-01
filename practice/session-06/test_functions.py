"""Tests for copied session 2 functions: pure results and raised errors."""

import pytest

from functions import (
    append_item,
    even_numbers,
    parse_age,
    sequence_stats,
    sorted_copy,
    square_numbers,
    zip_pairs,
)


def test_parse_age_reads_whole_number_and_strips_whitespace():
    assert parse_age(" 20 ") == 20


def test_parse_age_rejects_non_numeric_text():
    with pytest.raises(ValueError):
        parse_age("not-a-number")


def test_parse_age_rejects_negative_age():
    with pytest.raises(ValueError, match="negative"):
        parse_age("-1")


def test_sorted_copy_leaves_original_list_alone():
    original = [3, 1, 2]
    result = sorted_copy(original)
    assert result == [1, 2, 3]
    assert original == [3, 1, 2]


def test_append_item_returns_new_list():
    original = ["apple", "banana"]
    result = append_item(original, "orange")
    assert result == ["apple", "banana", "orange"]
    assert original == ["apple", "banana"]


def test_square_numbers_and_even_numbers():
    numbers = [1, 2, 3, 4]
    assert square_numbers(numbers) == [1, 4, 9, 16]
    assert even_numbers(numbers) == [2, 4]


def test_zip_pairs_stops_at_shortest_input():
    assert zip_pairs(["Alice", "Bob", "Charlie"], [1, 2]) == [
        ("Alice", 1),
        ("Bob", 2),
    ]


def test_sequence_stats_raises_on_empty_input():
    with pytest.raises(ValueError, match="at least one number"):
        sequence_stats([])
