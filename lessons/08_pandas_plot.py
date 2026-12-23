"""Session 8 — pandas head(), a saved plot, and a thumbnail written to lessons/output.

pandas_deal_csv_demo.py prints the head method instead of calling head().
matplot_demo.py calls plt.show(), which needs a display.
pil_demo.py overwrites output.png in the repo root.

Run:
    python3 lessons/08_pandas_plot.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # save files without opening a window
import matplotlib.pyplot as plt
import pandas as pd
from PIL import Image, ImageDraw

LESSON_DIR = Path(__file__).resolve().parent
DATA_CSV = LESSON_DIR / "data" / "shop.csv"
OUTPUT_DIR = LESSON_DIR / "output"


def load_shop(csv_path: Path = DATA_CSV) -> pd.DataFrame:
    frame = pd.read_csv(csv_path)
    frame["line_total"] = frame["price"] * frame["quantity"]
    return frame


def save_bar_chart(frame: pd.DataFrame, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots()
    ax.bar(frame["name"], frame["line_total"], label="line total")
    ax.set_xlabel("product")
    ax.set_ylabel("price × quantity")
    ax.set_title("Shop stock value")
    ax.legend()
    fig.tight_layout()
    fig.savefig(path)
    plt.close(fig)


def make_sample_image(path: Path) -> None:
    """Create a small source image so the lesson does not depend on input.png."""
    image = Image.new("RGB", (320, 200), color=(40, 90, 140))
    draw = ImageDraw.Draw(image)
    draw.rectangle((20, 20, 300, 180), outline=(255, 220, 120), width=4)
    draw.text((40, 90), "lesson image", fill=(255, 255, 255))
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)


def save_thumbnail(source: Path, dest: Path, size: tuple[int, int] = (120, 120)) -> tuple[int, int]:
    with Image.open(source) as image:
        image.thumbnail(size)  # keeps aspect ratio; size is a maximum box
        dest.parent.mkdir(parents=True, exist_ok=True)
        image.save(dest)
        return image.size


def main() -> None:
    frame = load_shop()
    print(frame.head())  # call the method; do not print frame.head
    print("total value:", float(frame["line_total"].sum()))

    chart_path = OUTPUT_DIR / "stock_value.png"
    save_bar_chart(frame, chart_path)
    print("wrote", chart_path)

    source = OUTPUT_DIR / "sample.png"
    thumb = OUTPUT_DIR / "sample_thumb.png"
    make_sample_image(source)
    new_size = save_thumbnail(source, thumb)
    print("thumbnail size:", new_size, "written to", thumb)


if __name__ == "__main__":
    main()
