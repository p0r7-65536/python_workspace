"""Session 3 — pathlib, UTF-8 files, JSON, and missing-file errors.

file_read_write.py uses relative paths and the platform default encoding.
This lesson builds paths from the script location so the current directory
does not matter.

Run from any folder:
    python3 lessons/02_pathlib_files.py
"""

from __future__ import annotations

import json
from pathlib import Path

LESSON_DIR = Path(__file__).resolve().parent
DATA_DIR = LESSON_DIR / "data"
OUTPUT_DIR = LESSON_DIR / "output"


def read_text(path: Path) -> str:
    """Read a UTF-8 text file. FileNotFoundError is left for the caller to handle."""
    with path.open("r", encoding="utf-8") as handle:
        return handle.read()


def write_text(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        handle.write(content)


def load_json(path: Path) -> object:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def dump_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2, ensure_ascii=False)
        handle.write("\n")


def main() -> None:
    sample_csv = DATA_DIR / "shop.csv"
    print("csv path:", sample_csv)
    print("csv exists:", sample_csv.exists())
    print("--- first lines of shop.csv ---")
    print(read_text(sample_csv).splitlines()[0])

    notes_path = OUTPUT_DIR / "notes.txt"
    write_text(notes_path, "pathlib keeps the folder next to the lesson.\n")
    print("wrote", notes_path)

    json_path = OUTPUT_DIR / "shop_summary.json"
    dump_json(json_path, {"source": sample_csv.name, "rows": 4})
    print("json:", load_json(json_path))

    missing = DATA_DIR / "does-not-exist.txt"
    try:
        read_text(missing)
    except FileNotFoundError:
        print(f"handled missing file: {missing.name}")


if __name__ == "__main__":
    main()
