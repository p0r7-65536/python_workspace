# Session 12 — Inventory CLI capstone

Practice from the Python learning schedule. The original demos stay in the repo root. Other session folders are unchanged.

This folder combines CSV loading, SQLite storage, a CLI, logging, and pytest.

## Setup

Python 3.12. The CLI uses the standard library. Tests need pytest:

```bash
python3 -m pip install -r practice/session-12/requirements.txt
```

Generated files go under `practice/session-12/output/` and stay out of git. Do not commit the database.

## Run the CLI

From the repo root:

```bash
python3 practice/session-12/cli.py --help
python3 practice/session-12/cli.py load
python3 practice/session-12/cli.py list
python3 practice/session-12/cli.py total
```

`load` reads `practice/session-12/data/shop.csv` by default and stores the rows in SQLite with parameterized SQL. You can pass another CSV path.

`list` and `total` read the stored products. Run `load` first.

Each command is logged to stderr and to `practice/session-12/output/inventory.log`.

## Run the tests

```bash
python3 -m pytest practice/session-12 -v
```

The tests cover `total_value()`, including a hand calculation, an empty inventory, and the sample CSV.

## Checkpoint

A new reader can follow this README, load the sample CSV, list products, print the total value, and run the tests without editing paths.
