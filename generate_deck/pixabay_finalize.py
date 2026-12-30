"""Download the Pixabay images chosen from the review sheets and save them as 640 x 640 PNGs on white.

Usage: pixabay_finalize.py <meta.json> <choices.json> <out_dir> [<env_file>]

meta.json comes from pixabay_query.py (several batches can be merged into one file); choices.json is
{word: thumbnail index}. Images already in <out_dir> are skipped. Credits {word: {"source": "pixabay", "id": N}}
are merged into <out_dir>/../image_sources.json. Pixabay URLs expire after 24 hours: with the env file
(PIXABAY_API_KEY) a fresh URL is requested by image id.
"""
import json
import os
import sys
import time
from io import BytesIO

import requests
from dotenv import dotenv_values
from PIL import Image, UnidentifiedImageError

from image_utils import fit_on_white


def fetch(hit: dict, key: str | None) -> Image.Image:
    """Download the image, asking the API for a fresh URL if the stored one has expired."""
    try:
        return Image.open(BytesIO(requests.get(hit["web"], timeout=60).content))
    except (UnidentifiedImageError, requests.RequestException):
        if not key:
            raise
        r = requests.get("https://pixabay.com/api/", params={"key": key, "id": hit["id"]}, timeout=30)
        r.raise_for_status()
        time.sleep(0.7)
        return Image.open(BytesIO(requests.get(r.json()["hits"][0]["webformatURL"], timeout=60).content))


def main() -> None:
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    meta_path, choices_path, out = sys.argv[1:4]
    key = dotenv_values(sys.argv[4])["PIXABAY_API_KEY"] if len(sys.argv) > 4 else None
    with open(meta_path, encoding="utf-8") as f:
        meta = json.load(f)
    with open(choices_path, encoding="utf-8") as f:
        choices = json.load(f)
    os.makedirs(out, exist_ok=True)
    credits_path = os.path.join(out, "..", "image_sources.json")
    credits = json.load(open(credits_path, encoding="utf-8")) if os.path.exists(credits_path) else {}
    for word, idx in choices.items():
        path = os.path.join(out, f"{word}.png")
        if os.path.exists(path):
            continue
        hit = meta[word][idx]
        fit_on_white(fetch(hit, key)).save(path)
        credits[word] = {"source": "pixabay", "id": hit["id"]}
        print("saved", word)
    with open(credits_path, "w", encoding="utf-8") as f:
        json.dump(credits, f, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
