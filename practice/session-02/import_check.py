"""Import session-02 functions from a second file and call them.

The checkpoint for this session: importing the functions must not print
demo output. This script imports first, then prints only its own results.
"""

from functions import (
    append_item,
    describe_person,
    dict_get,
    even_numbers,
    even_numbers_filter,
    join_all,
    merge_dicts,
    parse_age,
    sorted_copy,
    square_numbers,
    square_numbers_map,
    zip_pairs,
)


def main():
    messy = [3, 1, 4, 1, 5, 9]
    fruits = ["apple", "banana"]
    person = {"name": "Zhang San", "age": 20}

    print("imported parse_age:", parse_age("21"))
    print("imported sorted_copy:", sorted_copy(messy), "original:", messy)
    print("imported append_item:", append_item(fruits, "orange"), "original:", fruits)
    print("imported dict_get:", dict_get(person, "height", "Unknown"))
    print("imported merge_dicts:", merge_dicts(person, {"age": 21}))
    print("comprehension vs map:", square_numbers(messy), square_numbers_map(messy))
    print("comprehension vs filter:", even_numbers(messy), even_numbers_filter(messy))
    print("zip shortest:", zip_pairs(["Alice", "Bob", "Charlie"], [1, 2]))
    print("join_all:", join_all("session", "two", separator="/"))
    print("describe_person:", describe_person("Reed", session=2))

    try:
        parse_age("not-a-number")
    except ValueError as exc:
        print("parse_age rejected bad text:", exc)


if __name__ == "__main__":
    main()
