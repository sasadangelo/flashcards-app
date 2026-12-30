"""Download the Openclipart / Wikimedia / SVGRepo images chosen from the alt_query.py sheets.

Usage: alt_finalize.py <alt_dir> <choices.json> <out_dir>

choices.json is {tag: {word: index}}; <alt_dir>/meta_<tag>.json comes from alt_query.py. Saves
<out_dir>/<word>.png (640 x 640 on white; existing files are skipped). SVG files are rendered with rsvg-convert.
Credits (source, id, license, author, page) are merged into <out_dir>/../image_sources.json.
"""
import json
import os
import subprocess
import sys
import time
from io import BytesIO
from urllib.parse import quote

import requests
from PIL import Image, UnidentifiedImageError

from image_utils import fit_on_white

RENDER = 1200
UA = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120.0 Safari/537.36"
}
WIKI_UA = {"User-Agent": "flashcards-deck-builder/1.0 (educational app image search)"}


def download(url: str, headers: dict[str, str]) -> bytes:
    for _ in range(3):
        try:
            r = requests.get(url, headers=headers, timeout=60)
            if r.status_code == 200:
                return r.content
        except requests.RequestException:
            pass
        time.sleep(3)
    raise RuntimeError(f"download failed: {url}")


def load(hit: dict) -> Image.Image:
    """Return the full-size image; SVG files are rendered with rsvg-convert."""
    if hit["source"] == "wikimedia":
        url = "https://commons.wikimedia.org/wiki/Special:FilePath/" + quote(hit["id"].removeprefix("File:"))
        data = download(url, WIKI_UA)
    else:
        data = download(hit["full"], UA)
    if data.lstrip()[:5] in (b"<?xml", b"<svg ") or b"<svg" in data[:500]:
        data = subprocess.run(["rsvg-convert", "-w", str(RENDER), "-h", str(RENDER), "-a"], input=data,
                              capture_output=True, timeout=60, check=True).stdout
    return Image.open(BytesIO(data))


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    alt_dir, choices_path, out = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    credits_path = os.path.join(out, "..", "image_sources.json")
    credits = json.load(open(credits_path, encoding="utf-8")) if os.path.exists(credits_path) else {}
    with open(choices_path, encoding="utf-8") as f:
        choices = json.load(f)
    for tag, picks in choices.items():
        with open(os.path.join(alt_dir, f"meta_{tag}.json"), encoding="utf-8") as f:
            meta = json.load(f)
        for word, idx in picks.items():
            path = os.path.join(out, f"{word}.png")
            if os.path.exists(path):
                continue
            hit = meta[word][idx]
            try:
                fit_on_white(load(hit)).save(path)
            except (RuntimeError, subprocess.SubprocessError, OSError, UnidentifiedImageError) as e:
                print("FAILED", word, e)  # keep going: retry it later or send it to ai_gen.py
                continue
            credits[word] = {k: hit[k] for k in ("source", "id", "license", "author", "page") if hit.get(k)}
            print("saved", word)
            time.sleep(0.5)
    with open(credits_path, "w", encoding="utf-8") as f:
        json.dump(credits, f, indent=1, sort_keys=True)


if __name__ == "__main__":
    main()
