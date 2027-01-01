# Session 2 — Functions that take input and return values

Practice from the Python learning schedule. The original demos stay in the repo root.

## What to run

From the repo root:

```bash
python3 practice/session-02/functions.py
python3 practice/session-02/import_check.py
```

`functions.py` defines the reusable functions. Running it as a script prints a short demo. Importing it prints nothing.

`import_check.py` is the checkpoint: a second file imports those functions and calls them without running the demo prints.

## Notes from the original demos

- `list.append`, `extend`, `insert`, `remove`, and `dict.update` return `None`.
- `sorted` leaves the original list alone.
- `zip` stops at the shortest input.
- Prefer a list comprehension over `map` / `filter` with `lambda` for a simple transform.
- `parse_age(text)` returns an `int` or raises `ValueError`.
