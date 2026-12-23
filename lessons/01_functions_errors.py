"""Session 2 — functions that return values, plus basic error handling.

The original func_demo_*.py files mostly call builtins and print.
This lesson writes small functions another file can import.

Run from the repo root:
    python3 lessons/01_functions_errors.py
"""

from __future__ import annotations


def parse_age(text: str) -> int:
    """Turn user text into an age. Raise ValueError if the text is not a usable age."""
    age = int(text)  # int() already raises ValueError for "abc"
    if age < 0 or age > 130:
        raise ValueError(f"age out of range: {age}")
    return age


def summarize_numbers(numbers: list[int]) -> dict[str, float]:
    """Return count, total, and average. Empty input is an error, not a crash later."""
    if not numbers:
        raise ValueError("need at least one number")
    total = sum(numbers)
    return {
        "count": len(numbers),
        "total": total,
        "average": total / len(numbers),
    }


def even_squares(numbers: list[int]) -> list[int]:
    """Same idea as map/filter in func_demo_5.py, written as a comprehension."""
    return [n * n for n in numbers if n % 2 == 0]


def greet(name: str, punctuation: str = "!") -> str:
    """Default arguments belong on the function, not copied at every call site."""
    cleaned = name.strip()
    if not cleaned:
        raise ValueError("name is empty")
    return f"Hello, {cleaned}{punctuation}"


def read_age_from_text(text: str) -> str:
    """Show try/except: convert a failure into a message the caller can print."""
    try:
        age = parse_age(text)
    except ValueError as exc:
        return f"could not parse age {text!r}: {exc}"
    else:
        return f"parsed age {age}"


def main() -> None:
    print(greet("Reed"))
    print(summarize_numbers([3, 1, 4, 1, 5]))
    print("even squares:", even_squares([3, 1, 4, 1, 5, 9, 2]))
    print(read_age_from_text("30"))
    print(read_age_from_text("thirty"))
    print(read_age_from_text("-1"))


if __name__ == "__main__":
    main()
