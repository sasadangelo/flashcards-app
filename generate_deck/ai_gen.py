"""Generate flashcard images with Pollinations and build review sheets.

Usage: ai_gen.py <env_file> <prompts.json> <out_dir> <model> [variants]

prompts.json is {word: description of the picture}. The env file must define POLLINATIONS_API_KEY.
The model used for decks 8 and 9 is flux.2-pro (about 0.022 $ per image); variants defaults to 2.
Saves <out_dir>/<word>_<i>.png (existing files are skipped) and <out_dir>/sheet_NN.png with 12 words each.
Stops at once if the account has no credit left (HTTP 402).
Prompt rules: no text or letters, no flags, no real people. Describe exactly what must be visible
(e.g. a butcher's shop with no butcher inside). Check every image for stray text before using it.
"""
import json
import os
import sys
import time
from io import BytesIO
from urllib.parse import quote

import requests
from dotenv import dotenv_values
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

STYLE = (
    "Flat vector cartoon clipart, bright colors, clean bold outlines, isolated on a pure white background, "
    "centered, simple and clearly recognizable, children's flashcard illustration. "
    "No text, no letters, no numbers, no words, no watermark, no frame, no shadow background."
)
THUMB, PER_SHEET = 200, 12


def generate(key: str, model: str, prompt: str, seed: int) -> Image.Image | None:
    """Request one image; retry on transient errors, exit on missing credit."""
    url = f"https://gen.pollinations.ai/image/{quote(prompt)}?width=640&height=640&nologo=true&seed={seed}&model={model}"
    for attempt in range(5):
        try:
            r = requests.get(url, headers={"Authorization": f"Bearer {key}"}, timeout=180)
        except requests.RequestException as e:
            print(f"  network error: {e}")
            time.sleep(10)
            continue
        if r.status_code == 402:
            sys.exit("no credit left (402)")
        if r.status_code != 200:
            print(f"  HTTP {r.status_code}: {r.text[:120]}")
            if r.status_code == 400:  # usually moderation: rephrase the prompt
                return None
            time.sleep(10 * (attempt + 1))
            continue
        try:
            return Image.open(BytesIO(r.content)).convert("RGB")
        except UnidentifiedImageError:
            time.sleep(5)
    return None


def build_sheets(words: list[str], out: str, variants: int) -> None:
    font, small = ImageFont.load_default(size=16), ImageFont.load_default(size=14)
    for start in range(0, len(words), PER_SHEET):
        chunk = words[start : start + PER_SHEET]
        sheet = Image.new("RGB", (150 + variants * (THUMB + 10), len(chunk) * (THUMB + 10)), "white")
        d = ImageDraw.Draw(sheet)
        for row, word in enumerate(chunk):
            y = row * (THUMB + 10)
            d.text((5, y + THUMB // 2), word, fill="black", font=font)
            for i in range(variants):
                p = os.path.join(out, f"{word}_{i}.png")
                x = 150 + i * (THUMB + 10)
                if os.path.exists(p):
                    sheet.paste(Image.open(p).resize((THUMB, THUMB)), (x, y))
                d.text((x + 3, y + 2), str(i), fill="red", font=small)
            d.line([(0, y + THUMB + 5), (sheet.width, y + THUMB + 5)], fill="#ccc")
        sheet.save(os.path.join(out, f"sheet_{start // PER_SHEET:02d}.png"))


def main() -> None:
    if len(sys.argv) not in (5, 6):
        sys.exit(__doc__)
    env, pfile, out, model = sys.argv[1:5]
    variants = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    key = dotenv_values(env)["POLLINATIONS_API_KEY"]
    os.makedirs(out, exist_ok=True)
    with open(pfile, encoding="utf-8") as f:
        prompts = json.load(f)
    for word, desc in prompts.items():
        for i in range(variants):
            path = os.path.join(out, f"{word}_{i}.png")
            if os.path.exists(path):
                continue
            img = generate(key, model, f"{desc}. {STYLE}", 1000 + i * 7919 + len(word))
            if img is None:
                print(f"FAILED {word}_{i}")
                continue
            img.save(path)
            print(f"saved {word}_{i}", flush=True)
    build_sheets(list(prompts), out, variants)
    print("done")


if __name__ == "__main__":
    main()
