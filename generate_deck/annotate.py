"""Draw red arrows on deck images to point at the object the card is about.

Usage: annotate.py <png_dir> <spec.json> <backup_dir>

spec.json is {word: {"arrows": [[x1, y1, x2, y2], ...]}} on a 640 x 640 scale; the arrow head is at (x2, y2).
The clean image is copied to <backup_dir> the first time, and arrows are always redrawn from that copy, so a
word can be annotated again with new coordinates without stacking arrows.
"""
import json
import math
import os
import shutil
import sys

from PIL import Image, ImageDraw

SIZE = 640
SUPERSAMPLE = 2
RED = (220, 20, 20)
LINE_WIDTH = 9
HEAD_LENGTH = 34
HEAD_HALF_WIDTH = 15


def draw_arrow(draw: ImageDraw.ImageDraw, x1: float, y1: float, x2: float, y2: float) -> None:
    """Draw one arrow on a supersampled canvas, coordinates given on the 640 scale."""
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - HEAD_LENGTH * math.cos(a), y2 - HEAD_LENGTH * math.sin(a)
    s = SUPERSAMPLE
    draw.line([(x1 * s, y1 * s), (bx * s, by * s)], fill=RED, width=LINE_WIDTH * s)
    head = [
        (x2, y2),
        (bx + HEAD_HALF_WIDTH * math.sin(a), by - HEAD_HALF_WIDTH * math.cos(a)),
        (bx - HEAD_HALF_WIDTH * math.sin(a), by + HEAD_HALF_WIDTH * math.cos(a)),
    ]
    draw.polygon([(px * s, py * s) for px, py in head], fill=RED)


def annotate(png_dir: str, spec: dict[str, dict], backup_dir: str) -> None:
    """Redraw the arrows of every word in spec from its clean backup."""
    os.makedirs(backup_dir, exist_ok=True)
    for word, item in spec.items():
        path = os.path.join(png_dir, f"{word}.png")
        if not os.path.exists(path):
            print(f"missing {path}")
            continue
        clean = os.path.join(backup_dir, f"{word}.png")
        if not os.path.exists(clean):
            shutil.copy(path, clean)
        big = SIZE * SUPERSAMPLE
        img = Image.open(clean).convert("RGB").resize((big, big), Image.LANCZOS)
        draw = ImageDraw.Draw(img)
        for x1, y1, x2, y2 in item["arrows"]:
            draw_arrow(draw, x1, y1, x2, y2)
        img.resize((SIZE, SIZE), Image.LANCZOS).save(path)
        print("arrow", word)


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    png_dir, spec_path, backup_dir = sys.argv[1:4]
    with open(spec_path, encoding="utf-8") as f:
        annotate(png_dir, json.load(f), backup_dir)


if __name__ == "__main__":
    main()
