"""Copied session 2 functions used by the session 6 tests.

Source: cursor/session-02-functions-2499 practice/session-02/functions.py
Only the functions under test are copied here. The original branch is unchanged.
"""


def parse_age(text):
    """Parse an age from text and return it as an int.

    Leading and trailing whitespace is ignored. Raises ValueError when the
    text is not a whole number or the age is negative.
    """
    age = int(str(text).strip())
    if age < 0:
        raise ValueError(f"age cannot be negative: {text!r}")
    return age


def sorted_copy(items, reverse=False):
    """Return a new sorted list and leave the original items unchanged."""
    return sorted(items, reverse=reverse)


def append_item(items, item):
    """Return a new list with item added at the end."""
    result = list(items)
    result.append(item)
    return result


def square_numbers(numbers):
    """Return each number squared, using a list comprehension."""
    return [number ** 2 for number in numbers]


def even_numbers(numbers):
    """Return the even numbers, using a list comprehension."""
    return [number for number in numbers if number % 2 == 0]


def zip_pairs(left, right):
    """Pair items from two sequences and stop at the shortest input."""
    return list(zip(left, right))


def sequence_stats(numbers):
    """Return sum, min, and max of a non-empty sequence of numbers."""
    if not numbers:
        raise ValueError("sequence_stats needs at least one number")
    return {
        "sum": sum(numbers),
        "min": min(numbers),
        "max": max(numbers),
    }
