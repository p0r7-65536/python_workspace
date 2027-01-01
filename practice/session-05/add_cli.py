"""Add two numbers from the command line and log the run.

This is the session 5 practice CLI. It uses argparse for flags, a named
logger with a formatter, and exit code 1 when the input is not usable.
"""

from __future__ import annotations

import argparse
import logging
import sys
import tempfile
from pathlib import Path

LOGGER_NAME = "practice.session05.add"
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"
DEFAULT_LOG_FILE = Path(tempfile.gettempdir()) / "session05-add-cli.log"


def configure_logger(level: int, log_file: Path) -> logging.Logger:
    """Return a named logger that writes formatted lines to stderr and a file."""
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter(LOG_FORMAT)

    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setFormatter(formatter)
    logger.addHandler(stderr_handler)

    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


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


class SessionParser(argparse.ArgumentParser):
    """ArgumentParser that exits with code 1 on bad input."""

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        print(f"{self.prog}: error: {message}", file=sys.stderr)
        sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    parser = SessionParser(
        prog="add_cli.py",
        description="Add two numbers and print the sum.",
    )
    parser.add_argument("a", help="first number")
    parser.add_argument("b", help="second number")
    parser.add_argument(
        "--debug",
        action="store_true",
        help="log debug details and show a traceback if conversion or add fails",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=DEFAULT_LOG_FILE,
        help=f"log file path (default: {DEFAULT_LOG_FILE})",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    level = logging.DEBUG if args.debug else logging.INFO
    logger = configure_logger(level, args.log_file)

    logger.info("start: adding %r and %r", args.a, args.b)
    logger.debug("log file: %s", args.log_file)

    try:
        left = parse_number(args.a)
        right = parse_number(args.b)
        result = left + right
    except ValueError as exc:
        logger.error("bad input: %s", exc)
        if args.debug:
            logger.exception("conversion failed")
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except Exception:
        logger.error("failed to add %r and %r", args.a, args.b)
        if args.debug:
            logger.exception("add failed")
        return 1

    logger.info("result: %s", result)
    print(format_number(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
