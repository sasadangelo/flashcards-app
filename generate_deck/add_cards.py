"""Add cards to an existing app deck, or replace images of its cards; rebuild maps, name list and credits.

Usage: add_cards.py <deck_dir> <cards.json> <images_dir> <sources.json> [replace.json]

cards.json is a list of new cards; their images come from <images_dir>/<name>.png. sources.json is
{name: credit} for image_sources.json. replace.json {name: png path} swaps the images of existing cards.
Audio for new keys is created with gTTS; existing map entries are kept.
"""
import json
import os
import sys

from PIL import Image

from deck_utils import audio_keys, tts, write_deck_json, write_name_list
from image_utils import save_webp


def merge_map(path: str, folder: str, ext: str, wanted: list[str]) -> None:
    """Add the missing keys to a map file, keeping its existing entries, sorted by key."""
    with open(path, encoding="utf-8") as f:
        lines = f.read().rstrip().split("\n")
    head, body, tail = lines[0], lines[1:-1], lines[-1]
    have = {line.split(":")[0].strip().strip('"') for line in body}
    body += [f"  \"{k}\": require('./{folder}/{k}.{ext}')," for k in wanted if k not in have]
    body.sort(key=lambda line: line.split(":")[0].strip().strip('"'))
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join([head] + body + [tail]) + "\n")


def main() -> None:
    if len(sys.argv) not in (5, 6):
        sys.exit(__doc__)
    deck_dir, cards_path, images_dir, sources_file = sys.argv[1:5]
    replace = json.load(open(sys.argv[5], encoding="utf-8")) if len(sys.argv) > 5 else {}
    slug = os.path.basename(deck_dir.rstrip("/"))
    with open(os.path.join(deck_dir, "deck.json"), encoding="utf-8") as f:
        deck = json.load(f)
    sources_path = os.path.join(deck_dir, "image_sources.json")
    sources = json.load(open(sources_path, encoding="utf-8")) if os.path.exists(sources_path) else None
    with open(sources_file, encoding="utf-8") as f:
        credits = json.load(f)

    names = {c["name"] for c in deck["cards"]}
    with open(cards_path, encoding="utf-8") as f:
        new_cards = json.load(f)
    for c in new_cards:
        if c["name"] in names:
            sys.exit(f"already in deck: {c['name']}")
        deck["cards"].append(c)
        save_webp(Image.open(os.path.join(images_dir, f"{c['name']}.png")),
                  os.path.join(deck_dir, "images", f"{c['name']}.webp"))
        if sources is not None:
            sources[c["name"]] = credits[c["name"]]
    for name, png in replace.items():
        if name not in names:
            sys.exit(f"not in deck: {name}")
        save_webp(Image.open(png), os.path.join(deck_dir, "images", f"{name}.webp"))
        if sources is not None and name in credits:
            sources[name] = credits[name]
    deck["cards"].sort(key=lambda c: c["name"])

    keys = {k: text for c in deck["cards"] for k, text in audio_keys(c).items()}
    for k, text in keys.items():
        tts(text, os.path.join(deck_dir, "audio", f"{k}.mp3"))
    write_deck_json(os.path.join(deck_dir, "deck.json"), deck)
    if sources is not None:
        with open(sources_path, "w", encoding="utf-8") as f:
            f.write(json.dumps(sources, indent=2, sort_keys=True) + "\n")
    all_names = [c["name"] for c in deck["cards"]]
    merge_map(os.path.join(deck_dir, "imagesMap.ts"), "images", "webp", all_names)
    merge_map(os.path.join(deck_dir, "audiosMap.ts"), "audio", "mp3", list(keys))
    write_name_list(os.path.join(deck_dir, f"{slug}.txt"), all_names)
    print(slug, "cards:", len(deck["cards"]))


if __name__ == "__main__":
    main()
