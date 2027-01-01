"""Session 12 inventory CLI: load CSV, list products, show total value.

Each command is logged with a named logger. Products live in SQLite after
`load`. Paths default to this folder so the current directory does not matter.

Run from the repo root:
    python3 practice/session-12/cli.py --help
    python3 practice/session-12/cli.py load
    python3 practice/session-12/cli.py list
    python3 practice/session-12/cli.py total
"""

from __future__ import annotations

import argparse
import logging
import sys
from pathlib import Path

SESSION_DIR = Path(__file__).resolve().parent
if str(SESSION_DIR) not in sys.path:
    sys.path.insert(0, str(SESSION_DIR))

from inventory import (  # noqa: E402
    DEFAULT_CSV,
    DEFAULT_DB,
    Product,
    connect,
    create_schema,
    list_products,
    load_products,
    store_products,
    total_value,
)

LOGGER_NAME = "practice.session12.inventory"
LOG_FORMAT = "%(asctime)s %(levelname)s %(name)s: %(message)s"
DEFAULT_LOG_FILE = SESSION_DIR / "output" / "inventory.log"


def configure_logger(level: int, log_file: Path) -> logging.Logger:
    """Return a named logger that writes formatted lines to stderr and a file."""
    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level)
    logger.handlers.clear()
    logger.propagate = False

    formatter = logging.Formatter(LOG_FORMAT, datefmt="%Y-%m-%d %H:%M:%S")

    stderr_handler = logging.StreamHandler(sys.stderr)
    stderr_handler.setFormatter(formatter)
    logger.addHandler(stderr_handler)

    log_file.parent.mkdir(parents=True, exist_ok=True)
    file_handler = logging.FileHandler(log_file, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    return logger


class SessionParser(argparse.ArgumentParser):
    """ArgumentParser that exits with code 1 on bad input."""

    def error(self, message: str) -> None:
        self.print_usage(sys.stderr)
        print(f"{self.prog}: error: {message}", file=sys.stderr)
        sys.exit(1)


def build_parser() -> argparse.ArgumentParser:
    parser = SessionParser(
        prog="cli.py",
        description="Load a CSV inventory into SQLite, list products, and show total value.",
    )
    parser.add_argument(
        "--db",
        type=Path,
        default=DEFAULT_DB,
        help=f"SQLite database path (default: {DEFAULT_DB})",
    )
    parser.add_argument(
        "--log-file",
        type=Path,
        default=DEFAULT_LOG_FILE,
        help=f"log file path (default: {DEFAULT_LOG_FILE})",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="log debug details and show a traceback if a command fails",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    load_parser = sub.add_parser("load", help="read a CSV and store products in SQLite")
    load_parser.add_argument(
        "csv_path",
        nargs="?",
        type=Path,
        default=DEFAULT_CSV,
        help=f"CSV path (default: {DEFAULT_CSV})",
    )

    sub.add_parser("list", help="print every stored product")
    sub.add_parser("total", help="print the total stock value")
    return parser


def resolve_path(path: Path) -> Path:
    """Keep absolute paths; resolve relative paths from the current directory."""
    if path.is_absolute():
        return path
    return (Path.cwd() / path).resolve()


def format_product(product: Product) -> str:
    category = f" [{product.category}]" if product.category else ""
    return (
        f"{product.name}{category}: {product.quantity} x {product.price:.2f}"
        f" = {product.line_total():.2f}"
    )


def command_load(csv_path: Path, db_path: Path, logger: logging.Logger) -> int:
    logger.info("command load csv=%s db=%s", csv_path, db_path)
    try:
        products = load_products(csv_path)
    except FileNotFoundError:
        logger.error("CSV not found: %s", csv_path)
        print(f"error: CSV not found: {csv_path}", file=sys.stderr)
        return 1
    except (OSError, ValueError) as exc:
        logger.error("could not load %s: %s", csv_path, exc)
        print(f"error: {exc}", file=sys.stderr)
        return 1

    with connect(db_path) as connection:
        create_schema(connection)
        stored = store_products(connection, products)

    logger.info("stored %s products from %s", stored, csv_path)
    print(f"loaded {stored} products from {csv_path}")
    print(f"database: {db_path}")
    return 0


def require_products(db_path: Path, logger: logging.Logger) -> list[Product] | None:
    if not db_path.exists():
        logger.error("database missing: %s", db_path)
        print("error: no database yet. Run `load` first.", file=sys.stderr)
        return None
    with connect(db_path) as connection:
        create_schema(connection)
        products = list_products(connection)
    if not products:
        logger.error("database is empty: %s", db_path)
        print("error: inventory is empty. Run `load` first.", file=sys.stderr)
        return None
    return products


def command_list(db_path: Path, logger: logging.Logger) -> int:
    logger.info("command list db=%s", db_path)
    products = require_products(db_path, logger)
    if products is None:
        return 1
    for product in products:
        print(format_product(product))
    logger.info("listed %s products", len(products))
    return 0


def command_total(db_path: Path, logger: logging.Logger) -> int:
    logger.info("command total db=%s", db_path)
    products = require_products(db_path, logger)
    if products is None:
        return 1
    value = total_value(products)
    print(f"{value:.2f}")
    logger.info("total value: %.2f", value)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    db_path = resolve_path(args.db)
    log_file = resolve_path(args.log_file)
    level = logging.DEBUG if args.debug else logging.INFO
    logger = configure_logger(level, log_file)

    logger.debug("parsed command=%s", args.command)

    try:
        if args.command == "load":
            csv_path = resolve_path(args.csv_path)
            return command_load(csv_path, db_path, logger)
        if args.command == "list":
            return command_list(db_path, logger)
        if args.command == "total":
            return command_total(db_path, logger)
    except Exception:
        logger.error("command %s failed", args.command)
        if args.debug:
            logger.exception("traceback")
        else:
            print(f"error: command {args.command} failed", file=sys.stderr)
        return 1

    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
