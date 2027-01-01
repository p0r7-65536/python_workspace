"""Copied session 5 helpers used by the session 6 tests.

Source: cursor/session-05-cli-logging-43b1 practice/session-05/add_cli.py
The argparse CLI and logger setup stay on that branch.
"""


def parse_number(text: str) -> float:
    """Convert a CLI token to a float, or raise ValueError."""
    try:
        return float(text)
    except ValueError as exc:
        raise ValueError(f"{text!r} is not a number") from exc


def format_number(value: float) -> str:
    """Print whole numbers without a trailing .0."""
    if value.is_integer():
        return str(int(value))
    return str(value)
