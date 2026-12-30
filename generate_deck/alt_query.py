"""Search free image sources when Pixabay has nothing good, and build a review sheet like pixabay_query.py.

Usage: alt_query.py <queries.json> <out_dir> <tag>

queries.json is {word: search query}. Sources: Openclipart (CC0), Wikimedia Commons drawings and SVGRepo,
keeping only free licences (CC0, public domain, MIT, Apache, CC BY, SVG Repo licence; never NC, SA, GPL or
logos). Writes <out_dir>/meta_<tag>.json {word: [{"source", "id", "preview", "full", "license", "author",
"page"}]} for alt_finalize.py, and <out_dir>/sheet_<tag>.png whose thumbnails are labelled index + source
letter (o, w, s). SVG thumbnails need rsvg-convert (brew install librsvg).
Every source used must be credited on the app's Copyright page; CC BY images also need the author.
"""
import json
import os
import re
import subprocess
import sys
import time
from io import BytesIO
from urllib.parse import quote

import requests
from PIL import Image, ImageDraw, ImageFont, UnidentifiedImageError

UA = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/120 Safari/537.36"
}
WIKI_UA = {"User-Agent": "flashcards-deck-builder/1.0 (educational app image search)"}
FREE = re.compile(
    r"^(svg repo license|public domain|pd|cc0.*|cc[- ]?zero.*|mit( license)?|apache.*|cc[- ]by[- ]?[1-4]\.?\d*"
    r"|cc attribution|attribution cc by)$",
    re.I,
)
NOT_FREE = re.compile(r"(nc|sa|non.?commercial|share.?alike|logo|gpl)", re.I)
N_OPENCLIPART, N_WIKIMEDIA, N_SVGREPO, THUMB = 4, 3, 3, 150


def get(url: str, **kw) -> requests.Response | None:
    for _ in range(3):
        try:
            r = requests.get(url, timeout=30, **kw)
            if r.status_code == 200:
                return r
        except requests.RequestException:
            pass
        time.sleep(3)
    return None


def openclipart(q: str) -> list[dict]:
    r = get("https://openclipart.org/search/", params={"query": q}, headers=UA)
    if not r:
        return []
    ids = list(dict.fromkeys(re.findall(r'href="/detail/(\d+)/', r.text)))[:N_OPENCLIPART]
    return [{"source": "openclipart", "id": int(i), "preview": f"https://openclipart.org/image/200px/{i}",
             "full": f"https://openclipart.org/image/800px/{i}", "license": "CC0", "author": "",
             "page": f"https://openclipart.org/detail/{i}"} for i in ids]


def wikimedia(q: str) -> list[dict]:
    r = get("https://commons.wikimedia.org/w/api.php", headers=WIKI_UA, params={
        "action": "query", "format": "json", "generator": "search", "gsrsearch": f"{q} filetype:drawing",
        "gsrnamespace": 6, "gsrlimit": 12, "prop": "imageinfo", "iiprop": "url|extmetadata", "iiurlwidth": 640})
    if not r:
        return []
    pages = sorted(r.json().get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99))
    out = []
    for p in pages:
        info = (p.get("imageinfo") or [{}])[0]
        md = info.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        if not FREE.search(lic.strip()) or NOT_FREE.search(lic) or "thumburl" not in info:
            continue
        author = re.sub(r"<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()
        out.append({"source": "wikimedia", "id": p["title"], "preview": info["thumburl"], "full": info["thumburl"],
                    "license": lic, "author": author[:80], "page": info.get("descriptionurl", "")})
        if len(out) >= N_WIKIMEDIA:
            break
    return out


def svgrepo(q: str) -> list[dict]:
    r = get(f"https://www.svgrepo.com/vectors/{quote(q.replace(' ', '-'))}/", headers=UA)
    if not r:
        return []
    out = []
    for i, slug in list(dict.fromkeys(re.findall(r"/svg/(\d+)/([a-z0-9-]+)", r.text)))[:8]:
        page = get(f"https://www.svgrepo.com/svg/{i}/{slug}", headers=UA)
        if not page:
            continue
        m = re.search(r"LICENSE:</b>\s*<a[^>]*>([^<]+)</a>", page.text)
        lic = m.group(1).strip() if m else ""
        if not FREE.search(lic) or (NOT_FREE.search(lic) and "svg repo" not in lic.lower()):
            continue
        out.append({"source": "svgrepo", "id": int(i), "preview": f"https://www.svgrepo.com/show/{i}/{slug}.svg",
                    "full": f"https://www.svgrepo.com/show/{i}/{slug}.svg", "license": lic, "author": "",
                    "page": f"https://www.svgrepo.com/svg/{i}/{slug}"})
        if len(out) >= N_SVGREPO:
            break
        time.sleep(0.5)
    return out


def thumb(hit: dict) -> Image.Image | None:
    r = get(hit["preview"], headers=WIKI_UA if hit["source"] == "wikimedia" else UA)
    if not r:
        return None
    data = r.content
    try:
        if hit["source"] == "svgrepo":
            data = subprocess.run(["rsvg-convert", "-w", str(THUMB), "-h", str(THUMB), "-a"], input=data,
                                  capture_output=True, timeout=30, check=True).stdout
        return Image.open(BytesIO(data)).convert("RGBA")
    except (subprocess.SubprocessError, OSError, UnidentifiedImageError):
        return None


def build_sheet(meta: dict[str, list[dict]], path: str) -> None:
    cols = N_OPENCLIPART + N_WIKIMEDIA + N_SVGREPO
    font, small = ImageFont.load_default(size=15), ImageFont.load_default(size=13)
    sheet = Image.new("RGB", (130 + cols * (THUMB + 6), len(meta) * (THUMB + 6)), "white")
    d = ImageDraw.Draw(sheet)
    for row, (word, hits) in enumerate(meta.items()):
        y = row * (THUMB + 6)
        d.line([(0, y + THUMB + 3), (sheet.width, y + THUMB + 3)], fill="#ccc")
        d.text((4, y + 60), word, fill="black", font=font)
        for col, hit in enumerate(hits):
            t = thumb(hit)
            if t is None:
                continue
            t.thumbnail((THUMB, THUMB))
            bg = Image.new("RGBA", t.size, "white")
            bg.alpha_composite(t)
            x = 130 + col * (THUMB + 6)
            sheet.paste(bg.convert("RGB"), (x + (THUMB - t.width) // 2, y + (THUMB - t.height) // 2))
            d.text((x + 2, y + 1), f"{col}{hit['source'][0]}", fill="red", font=small)
    sheet.save(path)


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    qfile, out, tag = sys.argv[1:4]
    os.makedirs(out, exist_ok=True)
    with open(qfile, encoding="utf-8") as f:
        queries = json.load(f)
    meta = {}
    for word, q in queries.items():
        meta[word] = openclipart(q) + wikimedia(q) + svgrepo(q)
        time.sleep(0.5)
    with open(os.path.join(out, f"meta_{tag}.json"), "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=1)
    build_sheet(meta, os.path.join(out, f"sheet_{tag}.png"))
    print("done", tag, {w: len(v) for w, v in meta.items()})


if __name__ == "__main__":
    main()
