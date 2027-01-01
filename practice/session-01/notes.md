# Session 1 — Run what you already have

Orientation notes from running the existing demos. Other session files were left unchanged.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 --version   # Python 3.12.3
```

On this Linux VM, `python3 -m venv` first failed because `ensurepip` was missing. Installing `python3.12-venv` fixed that. `.venv/` stays local and is not committed.

`README.md` is only the title `# python_workspace`. It has no setup or run steps.

`requirements.txt` is a Windows `pip freeze`. It pins unused packages (Django, PyInstaller) and the wrong names for two libraries the demos actually use: `LinearRegression==0.0.1` is not `sklearn.linear_model.LinearRegression`, and `image==1.5.33` is not Pillow. Session 1 demos use only the standard library, so they ran before any install. `pip install -r requirements.txt` later succeeded on this VM (43 packages). `pywin32-ctypes` installed as a package, but `import pywin32_ctypes` still failed.

## How a script starts

`func_demo_2.py` through `func_demo_5.py` wrap their work in `if __name__ == '__main__':`. Running `python3 func_demo_2.py` from the repo root prints the demo. `import func_demo_2` prints nothing.

`enum_demo.py` has no such guard. Both `python3 enum_demo.py` and `import enum_demo` print the enum values and the `round()` results.

## What ran

Commands were run from the repo root with the virtualenv active.

| Script | Result |
| --- | --- |
| `func_demo_2.py` | Printed string split/join/strip/replace/case results. Exit 0. |
| `func_demo_3.py` | Printed list mutations. `append`, `extend`, `insert`, and `remove` printed `None`. Exit 0. |
| `func_demo_4.py` | Printed dict `get`, keys/values/items, and `update`. Exit 0. |
| `func_demo_5.py` | Printed `map`, `filter`, `reduce`, `zip`, `enumerate`. `zip` stopped at the three names. Exit 0. |
| `enum_demo.py` | Printed `Day.MONDAY`, weekend checks, `round(2.5) == 2`, `round(3.5) == 4`. Exit 0. |
| `func_demo_1.py` with piped name and age | Printed builtins, then `Your name is Reed and you are 20 years old`, then `help(print)`. Exit 0. |
| `file_read_write.py` | Printed `test_example_1.txt` and wrote `test_example_output_1.txt`. Exit 0. |

`func_demo_2.py` also ran when started from `/tmp` with an absolute script path, because it only prints.

## What failed or blocked

| Script | Result |
| --- | --- |
| `func_demo_1.py` with no stdin | Printed up to `What is your name?`, then `EOFError` on `input()`. In a terminal it waits for typing. |
| `http_request.py` before install | `ModuleNotFoundError: No module named 'requests'`. |
| `http_request.py` after install | `requests` imported, then `SSLError` against the placeholder URL `https://api.example.com/data`. |
| `db_connection.py` against the committed `database.db` | Immediate `sqlite3.IntegrityError: UNIQUE constraint failed: item.id`, because row `id=1` is already there. |
| `db_connection.py` first run after removing `database.db` | Created the table and inserted the row. Exit 0. |
| `db_connection.py` second run | Same `UNIQUE constraint failed: item.id`. Exit 1. The committed database was restored afterward. |
| `file_read_write.py` from `/tmp` | `FileNotFoundError` for `test_example_1.txt`, because the path is relative to the current working directory. |

## Generated files and git

`.venv/` is generated and must stay out of git. The same idea applies to files a demo writes: `file_read_write.py` rewrites `test_example_output_1.txt`, and `db_connection.py` writes `database.db`. Those outputs are machine or run artifacts, not source.

## Checkpoint

A script can be run from the repo root:

```bash
source .venv/bin/activate
python3 func_demo_2.py
python3 file_read_write.py
```

`func_demo_2.py` is a print-only demo: it reads values in memory and writes lines to the terminal. After it finishes, the repo files are unchanged.

`file_read_write.py` also prints, and it writes a file. `read_file('test_example_1.txt')` loads the sample text, `print(text)` shows it, and `write_file('test_example_output_1.txt', ...)` saves that text plus `New content here!`. The new file stays on disk after the process exits.

Checkpoint: passed. The print-only demos ran from the repo root, the file-writing demo produced `test_example_output_1.txt`, and the difference is whether the run leaves a file behind.
