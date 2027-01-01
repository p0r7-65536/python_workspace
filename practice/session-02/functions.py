"""Session 2 practice: functions with parameters, return values, and docstrings.

The original demos (func_demo_1.py through func_demo_5.py) mostly call builtins
at module level and print the results. These functions take input, return a
value, and stay silent on import. Demo prints live under
``if __name__ == '__main__'``.
"""

from functools import reduce


def sequence_length(value):
    """Return the length of a list, string, dict, or other sized object."""
    return len(value)


def convert_number_text(text):
    """Convert numeric text to int, float, and str forms.

    Returns a tuple ``(as_int, as_float, as_str)`` using the same conversions
    shown in func_demo_1.py.
    """
    as_int = int(text)
    as_float = float(text)
    as_str = str(as_int)
    return as_int, as_float, as_str


def parse_age(text):
    """Parse an age from text and return it as an int.

    Leading and trailing whitespace is ignored. Raises ValueError when the
    text is not a whole number or the age is negative.
    """
    age = int(str(text).strip())
    if age < 0:
        raise ValueError(f"age cannot be negative: {text!r}")
    return age


def number_range(stop, start=0, step=1):
    """Return a list of integers from start up to, but not including, stop.

    ``start`` and ``step`` have default arguments, matching range().
    """
    return list(range(start, stop, step))


def sequence_stats(numbers):
    """Return sum, min, and max of a non-empty sequence of numbers."""
    if not numbers:
        raise ValueError("sequence_stats needs at least one number")
    return {
        "sum": sum(numbers),
        "min": min(numbers),
        "max": max(numbers),
    }


def sorted_copy(items, reverse=False):
    """Return a new sorted list and leave the original items unchanged.

    This is the func_demo_1.py lesson: sorted() does not mutate its input.
    """
    return sorted(items, reverse=reverse)


def split_words(sentence):
    """Split a sentence on whitespace and return the list of words."""
    return sentence.split()


def join_words(words, separator=" "):
    """Join words with separator. The default separator is a single space."""
    return separator.join(words)


def strip_text(text):
    """Return text with leading and trailing whitespace removed."""
    return text.strip()


def replace_substring(text, old, new):
    """Return a copy of text with old replaced by new.

    Strings are immutable, so the original text is left unchanged.
    """
    return text.replace(old, new)


def change_case(text, upper=False):
    """Return text in lower case, or upper case when upper is True."""
    if upper:
        return text.upper()
    return text.lower()


def append_item(items, item):
    """Return a new list with item added at the end.

    list.append() mutates in place and returns None. This function copies
    first so the caller can keep the original list and use the return value.
    """
    result = list(items)
    result.append(item)
    return result


def extend_items(items, extra):
    """Return a new list with every element of extra added at the end.

    list.extend() also returns None; the useful result is the updated list.
    """
    result = list(items)
    result.extend(extra)
    return result


def insert_item(items, index, item):
    """Return a new list with item inserted at index."""
    result = list(items)
    result.insert(index, item)
    return result


def remove_first(items, item):
    """Return a new list with the first matching item removed.

    Raises ValueError when item is not present, same as list.remove().
    """
    result = list(items)
    result.remove(item)
    return result


def pop_last(items):
    """Return a pair ``(popped_item, remaining_list)``.

    list.pop() returns the removed value. This function also returns the
    leftover list so both pieces of information are available.
    """
    result = list(items)
    popped = result.pop()
    return popped, result


def dict_get(mapping, key, default=None):
    """Return mapping[key], or default when the key is missing.

    dict.get() reads a value. It does not add a key.
    """
    return mapping.get(key, default)


def dict_keys_values_items(mapping):
    """Return the dict's keys, values, and items as lists."""
    return list(mapping.keys()), list(mapping.values()), list(mapping.items())


def merge_dicts(base, extra):
    """Return a new dict with extra merged into a copy of base.

    dict.update() mutates in place and returns None. This function returns
    the merged mapping instead.
    """
    result = dict(base)
    result.update(extra)
    return result


def square_numbers(numbers):
    """Return each number squared, using a list comprehension."""
    return [number ** 2 for number in numbers]


def square_numbers_map(numbers):
    """Return each number squared, using map() and lambda.

    Prefer square_numbers() for this simple transform. map() is kept here
    so the two styles can be compared.
    """
    return list(map(lambda number: number ** 2, numbers))


def even_numbers(numbers):
    """Return the even numbers, using a list comprehension."""
    return [number for number in numbers if number % 2 == 0]


def even_numbers_filter(numbers):
    """Return the even numbers, using filter() and lambda.

    Prefer even_numbers() for this simple filter. filter() is kept here
    so the two styles can be compared.
    """
    return list(filter(lambda number: number % 2 == 0, numbers))


def product(numbers):
    """Return the product of numbers using functools.reduce."""
    return reduce(lambda left, right: left * right, numbers)


def zip_pairs(left, right):
    """Pair items from two sequences and stop at the shortest input.

    zip() ends when either iterable is exhausted, as in func_demo_5.py.
    """
    return list(zip(left, right))


def numbered_items(items, start=0):
    """Return (index, item) pairs. The default start index is 0."""
    return list(enumerate(items, start=start))


def join_all(*parts, separator=" "):
    """Join any number of positional strings. separator is keyword-only."""
    return separator.join(str(part) for part in parts)


def describe_person(name, **details):
    """Build a short description from a name and extra keyword fields."""
    extras = ", ".join(f"{key}={value}" for key, value in details.items())
    if extras:
        return f"{name} ({extras})"
    return name


def demo():
    """Print a short walkthrough. Called only when this file is run as a script."""
    messy = [3, 1, 4, 1, 5, 9, 2, 6, 5, 3, 5, 8, 9, 7, 9, 3]
    fruits = ["apple", "banana", "orange"]
    person = {"name": "Zhang San", "age": 20, "title": "The outlaw"}

    print("length of messy:", sequence_length(messy))
    print("parse_age(' 20 '):", parse_age(" 20 "))
    print("sorted_copy leaves original:", messy, sorted_copy(messy))
    print("append_item returns:", append_item(fruits, "grapes"))
    print("original fruits unchanged:", fruits)
    print("dict_get missing key:", dict_get(person, "height", "Unknown"))
    print("merge_dicts:", merge_dicts(person, {"age": 21, "trait": "notorious"}))
    print("squares (comprehension):", square_numbers(messy))
    print("squares (map):", square_numbers_map(messy))
    print("evens (comprehension):", even_numbers(messy))
    print("evens (filter):", even_numbers_filter(messy))
    print("zip stops at shortest:", zip_pairs(["Alice", "Bob", "Charlie"], [1, 2, 3, 4, 5, 6]))
    print("join_all:", join_all("python", "is", "fun", separator="-"))
    print("describe_person:", describe_person("Reed", age=20, city="Shanghai"))


if __name__ == "__main__":
    demo()
