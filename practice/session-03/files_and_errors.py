"""Session 3 practice: UTF-8 files, pathlib, missing-file errors, and JSON.

file_read_write.py opens relative names with the platform default encoding.
This script keeps sample files next to itself so the current directory
does not matter. A path you pass on the command line is resolved from
where you run the script.

Run from any folder:
    python3 /path/to/practice/session-03/files_and_errors.py
    python3 /path/to/practice/session-03/files_and_errors.py notes.txt
    python3 /path/to/practice/session-03/files_and_errors.py /tmp/missing.txt
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
DEFAULT_TEXT = SCRIPT_DIR / "notes.txt"
DEFAULT_JSON = SCRIPT_DIR / "inventory.json"
OUTPUT_DIR = SCRIPT_DIR / "output"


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


def resolve_text_path(raw: str | None) -> Path:
    """Default to the sample next to this script; otherwise use the given path."""
    if raw is None:
        return DEFAULT_TEXT
    given = Path(raw)
    if given.is_absolute():
        return given
    return (Path.cwd() / given).resolve()


def copy_text_with_note(source: Path, destination: Path) -> str | None:
    """Read source, write a copy, and report a missing file without crashing."""
    text = None
    try:
        text = read_text(source)
    except FileNotFoundError:
        print(f"Could not read {source}: file not found.")
        return None
    except OSError as exc:
        print(f"Could not read {source}: {exc}")
        return None
    else:
        write_text(destination, text.rstrip() + "\nCopied by session 3 practice.\n")
        print(f"Read {source}")
        print(text)
        print(f"Wrote {destination}")
        return text
    finally:
        print(f"Finished text step for {source.name}")


def round_trip_json(source: Path, destination: Path) -> object | None:
    """Load a JSON file and dump a small summary beside the script."""
    try:
        payload = load_json(source)
    except FileNotFoundError:
        print(f"Could not load {source}: file not found.")
        return None
    except json.JSONDecodeError as exc:
        print(f"Could not parse {source}: {exc}")
        return None
    else:
        items = payload.get("items", []) if isinstance(payload, dict) else []
        summary = {
            "source": source.name,
            "item_count": len(items),
            "names": [item.get("name") for item in items if isinstance(item, dict)],
        }
        dump_json(destination, summary)
        print(f"Loaded JSON from {source}")
        print("summary:", summary)
        print(f"Dumped JSON to {destination}")
        return payload
    finally:
        print(f"Finished JSON step for {source.name}")


def main(argv: list[str]) -> int:
    text_path = resolve_text_path(argv[1] if len(argv) > 1 else None)
    text_out = OUTPUT_DIR / "notes_copy.txt"
    json_out = OUTPUT_DIR / "inventory_summary.json"

    print(f"script dir: {SCRIPT_DIR}")
    print(f"cwd: {Path.cwd()}")
    print(f"text path: {text_path}")

    text = copy_text_with_note(text_path, text_out)
    payload = round_trip_json(DEFAULT_JSON, json_out)

    missing = SCRIPT_DIR / "does-not-exist.txt"
    print("--- missing file check ---")
    copy_text_with_note(missing, OUTPUT_DIR / "should_not_exist.txt")

    if text is None or payload is None:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
