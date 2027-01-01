"""Run the session 1 standard-library demos from the repo root.

Usage (from the repo root, with .venv active):

    python3 practice/session-01/run_demos.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]

PRINT_ONLY = [
    "func_demo_2.py",
    "func_demo_3.py",
    "func_demo_4.py",
    "func_demo_5.py",
    "enum_demo.py",
]


def run_script(script: str, stdin: str | None = None) -> int:
    print(f"===== {script} =====", flush=True)
    completed = subprocess.run(
        [sys.executable, script],
        cwd=REPO_ROOT,
        input=stdin,
        text=True,
    )
    print(f"exit={completed.returncode}", flush=True)
    return completed.returncode


def main() -> int:
    failures = 0
    for script in PRINT_ONLY:
        if run_script(script) != 0:
            failures += 1

    # Piped answers so input() does not block.
    if run_script("func_demo_1.py", stdin="Reed\n20\n") != 0:
        failures += 1

    if run_script("file_read_write.py") != 0:
        failures += 1

    print("===== expected issues =====", flush=True)
    print("func_demo_1.py waits on input() when stdin is a terminal.", flush=True)
    print("http_request.py needs the requests package.", flush=True)
    print("db_connection.py fails on a second run: UNIQUE constraint failed: item.id", flush=True)
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
