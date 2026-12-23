# Lessons

These examples sit beside the original demos at the repo root. They cover the next steps from the learning plan: functions that return values, errors, pathlib, classes, a CLI, logging, tests, HTTP, secrets, pandas, SQLite, and honest ML metrics.

The old files are unchanged. Run everything from the **repo root**.

## Setup

Python 3.12 is enough for the standard-library lessons. Sessions 7, 8, and 10 need extra packages:

```bash
python3 -m pip install -r lessons/requirements.txt
```

Generated files go to `lessons/output/`, which is gitignored.

## How to run each example

| File | Plan session | What it teaches | Command |
| --- | --- | --- | --- |
| `01_functions_errors.py` | Session 2 | Functions, return values, `try` / `except` | `python3 lessons/01_functions_errors.py` |
| `02_pathlib_files.py` | Session 3 | `pathlib`, UTF-8, JSON, missing files | `python3 lessons/02_pathlib_files.py` |
| `03_classes_dataclasses.py` | Session 4 | `Enum`, dataclass, a small class | `python3 lessons/03_classes_dataclasses.py` |
| `shop_types.py` | Session 4 | Importable types used by later lessons | imported, not run |
| `04_cli.py` | Session 5 | `argparse` subcommands and exit codes | `python3 lessons/04_cli.py list` |
| `05_logging.py` | Session 5 | Named logger and formatter | `python3 lessons/05_logging.py` |
| `inventory.py` | Sessions 5–6 | CSV helpers shared by the CLI and tests | imported, not run |
| `test_inventory.py` | Session 6 | pytest | `python3 -m pytest lessons/test_inventory.py` |
| `06_http_json.py` | Session 7 | Local HTTP server, timeout, status, JSON | `python3 lessons/06_http_json.py` |
| `10_secrets_env.py` | Session 7 | Load mail settings from the environment; does not send mail | `python3 lessons/10_secrets_env.py` |
| `08_pandas_plot.py` | Session 8 | `DataFrame.head()`, saved plot, thumbnail | `python3 lessons/08_pandas_plot.py` |
| `07_sqlite.py` | Session 9 | Parameterized SQLite that can run twice | `python3 lessons/07_sqlite.py` |
| `09_ml_eval.py` | Sessions 10–11 | MAE, R², classification report, scaled KNN | `python3 lessons/09_ml_eval.py` |
| `11_schedule_bounded.py` | Optional after session 5 | A repeating job that stops | `python3 lessons/11_schedule_bounded.py` |

More CLI checks:

```bash
python3 lessons/04_cli.py total
python3 lessons/04_cli.py find cake
python3 lessons/04_cli.py find missing; echo exit:$?
```

Session 1 is setup and reading the original demos. Session 12 is the capstone: combine the CLI, SQLite, logging, and tests.

`10_secrets_env.py` never contains a password. If you set `SMTP_HOST`, `SMTP_USER`, and `SMTP_PASSWORD`, it prints the host and user only.
