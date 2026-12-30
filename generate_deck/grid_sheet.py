"""Contact sheet with a labelled grid over each image, to read off arrow coordinates for annotate.py.

Usage: grid_sheet.py <png_dir> <out.png> <word> [<word> ...]

Each image is shown at half size with a line every 80 px of the 640 scale; the labels are 640-scale values.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

THUMB = 320
COLS = 4
STEP = 80


def grid_sheet(png_dir: str, out: str, words: list[str]) -> None:
    font = ImageFont.load_default(size=11)
    rows = (len(words) + COLS - 1) // COLS
    sheet = Image.new("RGB", (COLS * THUMB, rows * (THUMB + 18)), "white")
    d = ImageDraw.Draw(sheet)
    scale = THUMB / 640
    for i, w in enumerate(words):
        x, y = (i % COLS) * THUMB, (i // COLS) * (THUMB + 18)
        sheet.paste(Image.open(os.path.join(png_dir, f"{w}.png")).convert("RGB").resize((THUMB, THUMB)), (x, y))
        for g in range(STEP, 640, STEP):
            p = int(g * scale)
            d.line([(x + p, y), (x + p, y + THUMB)], fill="#00a2ff")
            d.line([(x, y + p), (x + THUMB, y + p)], fill="#00a2ff")
            d.text((x + p + 1, y + 1), str(g), fill="#0066cc", font=font)
            d.text((x + 1, y + p + 1), str(g), fill="#0066cc", font=font)
        d.text((x + 3, y + THUMB + 2), w, fill="red", font=font)
    sheet.save(out)


def main() -> None:
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    grid_sheet(sys.argv[1], sys.argv[2], sys.argv[3:])


if __name__ == "__main__":
    main()
