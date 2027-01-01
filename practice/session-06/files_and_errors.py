"""Copied session 3 file helpers used by the session 6 tests.

Source: cursor/session-03-files-errors-b563 practice/session-03/files_and_errors.py
The demo main() and print-heavy copy helpers stay on that branch.
"""

from __future__ import annotations

import json
from pathlib import Path


def read_text(path: Path) -> str:
    """Read a text file as UTF-8."""
    with path.open("r", encoding="utf-8") as handle:
        return handle.read()


def write_text(path: Path, content: str) -> None:
    """Write a text file as UTF-8, creating parent folders if needed."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        handle.write(content)


def load_json(path: Path) -> object:
    """Load JSON from a UTF-8 file."""
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def dump_json(path: Path, payload: object) -> None:
    """Write JSON as UTF-8 with readable indentation."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
        handle.write("\n")
