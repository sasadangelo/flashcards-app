"""Review sheets for a deck: image, word with synonyms, and front note, 24 cards per sheet.

Usage: review_sheets.py <deck_dir> <out_prefix> [<names.txt>]

<deck_dir> holds deck.json and images/<name>.webp. With names.txt (one card name per line) only those cards
are shown, in that order. Writes <out_prefix>_01.png, <out_prefix>_02.png, ...
"""
import json
import os
import sys

from PIL import Image, ImageDraw, ImageFont

THUMB = 260
COLS = 6
PER_SHEET = 24
NOTE_CHARS = 38


def review_sheets(deck_dir: str, prefix: str, order: list[str] | None = None) -> int:
    """Write the sheets and return how many were written."""
    with open(os.path.join(deck_dir, "deck.json"), encoding="utf-8") as f:
        cards = json.load(f)["cards"]
    if order:
        pos = {n: i for i, n in enumerate(order)}
        cards = sorted((c for c in cards if c["name"] in pos), key=lambda c: pos[c["name"]])
    big, small = ImageFont.load_default(size=20), ImageFont.load_default(size=14)
    for s in range(0, len(cards), PER_SHEET):
        chunk = cards[s : s + PER_SHEET]
        rows = (len(chunk) + COLS - 1) // COLS
        sheet = Image.new("RGB", (COLS * (THUMB + 10), rows * (THUMB + 70)), "white")
        d = ImageDraw.Draw(sheet)
        for i, c in enumerate(chunk):
            x, y = (i % COLS) * (THUMB + 10), (i // COLS) * (THUMB + 70)
            img = Image.open(os.path.join(deck_dir, "images", f"{c['name']}.webp")).convert("RGB")
            sheet.paste(img.resize((THUMB, THUMB)), (x, y))
            d.rectangle([x, y, x + THUMB, y + THUMB], outline="#ccc")
            label = c["back"] + (" / " + " / ".join(c["synonyms"]) if c.get("synonyms") else "")
            d.text((x + 2, y + THUMB + 4), label, fill="black", font=big)
            note = c.get("front_note", "")
            d.text((x + 2, y + THUMB + 30), note[:NOTE_CHARS], fill="#444", font=small)
            if len(note) > NOTE_CHARS:
                d.text((x + 2, y + THUMB + 46), note[NOTE_CHARS : 2 * NOTE_CHARS], fill="#444", font=small)
        sheet.save(f"{prefix}_{s // PER_SHEET + 1:02d}.png")
    return (len(cards) + PER_SHEET - 1) // PER_SHEET


def main() -> None:
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    order = None
    if len(sys.argv) == 4:
        with open(sys.argv[3], encoding="utf-8") as f:
            order = [line.strip() for line in f if line.strip()]
    print("sheets", review_sheets(sys.argv[1], sys.argv[2], order))


if __name__ == "__main__":
    main()
