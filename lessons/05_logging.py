"""Session 5 — a named logger with a formatter. No sleep, no root-logger clutter.

logging_demo.py writes DEBUG:root:... to app_log.log and waits two seconds.
This lesson logs to lessons/output/lesson.log and also to the console.

Run:
    python3 lessons/05_logging.py
"""

from __future__ import annotations

import logging
from pathlib import Path

OUTPUT_DIR = Path(__file__).resolve().parent / "output"
LOG_PATH = OUTPUT_DIR / "lesson.log"


def init_logger() -> logging.Logger:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    logger = logging.getLogger("lessons.shop")
    logger.setLevel(logging.DEBUG)
    logger.handlers.clear()

    formatter = logging.Formatter(
        "%(asctime)s %(levelname)s %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    file_handler = logging.FileHandler(LOG_PATH, encoding="utf-8")
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(formatter)
    logger.addHandler(console)

    logger.propagate = False
    return logger


def divide(logger: logging.Logger, left: float, right: float) -> float | None:
    logger.debug("divide %s / %s", left, right)
    try:
        result = left / right
    except ZeroDivisionError:
        logger.error("cannot divide %s by zero", left)
        return None
    logger.info("result = %.2f", result)
    return result


def main() -> None:
    logger = init_logger()
    logger.info("logging lesson started")
    divide(logger, 10, 4)
    divide(logger, 10, 0)
    logger.info("wrote %s", LOG_PATH)


if __name__ == "__main__":
    main()
