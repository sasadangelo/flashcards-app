"""Search Pixabay for candidate images and build a review sheet with 6 numbered thumbnails per word.

Usage: pixabay_query.py <env_file> <queries.json> <out_dir> <tag>

queries.json is {word: search query}. The env file must define PIXABAY_API_KEY. Vectors are searched first,
then illustrations. Writes <out_dir>/meta_<tag>.json (the candidates, for pixabay_finalize.py) and
<out_dir>/sheet_<tag>.png (thumbnails numbered 0-5). Keep batches to about 15 words.
"""
import json
import os
import sys
import time
from io import BytesIO

import requests
from dotenv import dotenv_values
from PIL import Image, ImageDraw, ImageFont

API = "https://pixabay.com/api/"
PER_WORD = 6
THUMB = 150


def search(key: str, query: str) -> list[dict]:
    """Return up to PER_WORD hits, vectors first and then illustrations."""
    hits: list[dict] = []
    for image_type in ("vector", "illustration"):
        params = {"key": key, "q": query, "image_type": image_type, "per_page": 20, "safesearch": "true"}
        data: dict = {"hits": []}
        for _ in range(4):
            try:
                r = requests.get(API, params=params, timeout=30)
                if r.status_code == 429:  # rate limit: wait and retry
                    time.sleep(30)
                    continue
                r.raise_for_status()
                data = r.json()
                break
            except requests.RequestException:
                time.sleep(5)
        hits += data["hits"]
        time.sleep(0.7)
        if len(hits) >= PER_WORD:
            break
    return [{"id": h["id"], "preview": h["previewURL"], "web": h["webformatURL"], "tags": h["tags"]} for h in hits[:PER_WORD]]


def build_sheet(meta: dict[str, list[dict]], path: str) -> None:
    font, small = ImageFont.load_default(size=15), ImageFont.load_default(size=14)
    sheet = Image.new("RGB", (130 + PER_WORD * (THUMB + 6), len(meta) * (THUMB + 6)), "white")
    d = ImageDraw.Draw(sheet)
    for row, (word, hits) in enumerate(meta.items()):
        y = row * (THUMB + 6)
        d.line([(0, y + THUMB + 3), (sheet.width, y + THUMB + 3)], fill="#ccc")
        d.text((4, y + 60), word, fill="black", font=font)
        for col, h in enumerate(hits):
            try:
                t = Image.open(BytesIO(requests.get(h["preview"], timeout=30).content)).convert("RGBA")
            except (requests.RequestException, OSError):
                continue
            bg = Image.new("RGBA", t.size, "white")
            bg.alpha_composite(t)
            x = 130 + col * (THUMB + 6)
            sheet.paste(bg.convert("RGB"), (x + (THUMB - t.width) // 2, y + (THUMB - t.height) // 2))
            d.text((x + 2, y + 1), str(col), fill="red", font=small)
    sheet.save(path)


def main() -> None:
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    env, qfile, out, tag = sys.argv[1:5]
    key = dotenv_values(env)["PIXABAY_API_KEY"]
    os.makedirs(out, exist_ok=True)
    with open(qfile, encoding="utf-8") as f:
        queries = json.load(f)
    meta = {w: search(key, q) for w, q in queries.items()}
    with open(os.path.join(out, f"meta_{tag}.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)
    build_sheet(meta, os.path.join(out, f"sheet_{tag}.png"))
    print("done", tag, {w: len(v) for w, v in meta.items()})


if __name__ == "__main__":
    main()
