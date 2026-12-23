"""Session 5 — a command-line tool that prints its result and sets an exit code.

argparse_demo.py builds a parser, then never prints the sum it returns.
This lesson prints the answer and returns 1 when the input is unusable.

Run:
    python3 lessons/04_cli.py list
    python3 lessons/04_cli.py total
    python3 lessons/04_cli.py find cake
    python3 lessons/04_cli.py --help
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Allow `python3 lessons/04_cli.py` from the repo root.
sys.path.insert(0, str(Path(__file__).resolve().parent))

from inventory import find_product, load_products, total_value  # noqa: E402


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Look at the sample shop inventory.")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("list", help="print every product")
    sub.add_parser("total", help="print the total stock value")

    find_parser = sub.add_parser("find", help="print one product by name")
    find_parser.add_argument("name", help="product name, for example cake")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    products = load_products()

    if args.command == "list":
        for product in products:
            print(f"{product.name}: {product.quantity} x {product.price:.2f}")
        return 0

    if args.command == "total":
        print(f"{total_value(products):.2f}")
        return 0

    if args.command == "find":
        try:
            product = find_product(products, args.name)
        except KeyError:
            print(f"no product named {args.name!r}", file=sys.stderr)
            return 1
        print(f"{product.name}: {product.line_total():.2f}")
        return 0

    parser.error(f"unknown command {args.command}")
    return 2


if __name__ == "__main__":
    sys.exit(main())
