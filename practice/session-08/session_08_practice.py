"""Session 8 practice: pandas head(), a saved plot, and a resized image copy.

Reads:
- pandas_deal_csv_demo.py prints the head method. Call head() instead.
- matplot_demo.py uses plt.show(), which needs a display. Save a PNG instead.
- pil_demo.py uses thumbnail(), which keeps aspect ratio, and overwrites output.png.

Run from any directory:
    python3 practice/session-08/session_08_practice.py
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # write files without opening a window
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image, ImageDraw

SESSION_DIR = Path(__file__).resolve().parent
DATA_DIR = SESSION_DIR / "data"
CSV_PATH = DATA_DIR / "sales.csv"
SOURCE_IMAGE = DATA_DIR / "sample.png"
OUTPUT_DIR = SESSION_DIR / "output"


def load_sales(csv_path: Path = CSV_PATH) -> pd.DataFrame:
    """Load the sales table and add a line_total column."""
    frame = pd.read_csv(csv_path)
    frame["line_total"] = frame["units"] * frame["price"]
    return frame


def save_line_plot(frame: pd.DataFrame, path: Path) -> None:
    """Save a line plot of daily line totals. Does not call plt.show()."""
    path.parent.mkdir(parents=True, exist_ok=True)
    daily = frame.groupby("day", sort=False)["line_total"].sum()
    fig, ax = plt.subplots()
    ax.plot(daily.index, daily.values, marker="o", label="daily total")
    ax.set_xlabel("day")
    ax.set_ylabel("units × price")
    ax.set_title("Daily sales")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def ensure_sample_image(path: Path) -> None:
    """Create a small source PNG if the committed sample is missing."""
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    image = Image.new("RGB", (320, 200), color=(40, 90, 140))
    draw = ImageDraw.Draw(image)
    draw.rectangle((20, 20, 300, 180), outline=(255, 220, 120), width=4)
    draw.text((48, 90), "session 8", fill=(255, 255, 255))
    image.save(path)


def file_digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save_resized_copy(source: Path, dest: Path, size: tuple[int, int]) -> tuple[int, int]:
    """Write a resized copy. resize() uses the exact size and may change aspect ratio."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        resized = image.resize(size)
        resized.save(dest)
        return resized.size


def save_thumbnail_copy(source: Path, dest: Path, size: tuple[int, int]) -> tuple[int, int]:
    """Write a thumbnail copy. thumbnail() fits inside size and keeps aspect ratio."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(source) as image:
        image.thumbnail(size)
        image.save(dest)
        return image.size


def main() -> None:
    frame = load_sales()
    print("head() first rows:")
    print(frame.head())  # call the method; frame.head is the method object
    print("line_total sum:", float(frame["line_total"].sum()))

    plot_path = OUTPUT_DIR / "daily_sales.png"
    save_line_plot(frame, plot_path)
    print("wrote plot:", plot_path)

    ensure_sample_image(SOURCE_IMAGE)
    original_digest = file_digest(SOURCE_IMAGE)
    with Image.open(SOURCE_IMAGE) as original:
        original_size = original.size

    resized_path = OUTPUT_DIR / "sample_resized.png"
    thumb_path = OUTPUT_DIR / "sample_thumb.png"
    resized_size = save_resized_copy(SOURCE_IMAGE, resized_path, (160, 160))
    thumb_size = save_thumbnail_copy(SOURCE_IMAGE, thumb_path, (160, 160))

    if file_digest(SOURCE_IMAGE) != original_digest:
        raise RuntimeError(f"source image changed: {SOURCE_IMAGE}")

    print("source size:", original_size, "unchanged at", SOURCE_IMAGE)
    print("resize((160, 160)) size:", resized_size, "written to", resized_path)
    print("thumbnail((160, 160)) size:", thumb_size, "written to", thumb_path)


if __name__ == "__main__":
    main()
