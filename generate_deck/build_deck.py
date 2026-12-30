"""Build an app deck folder from a staging folder.

Usage: build_deck.py <staging_dir> <deck_dir> <slug> "<deck name>"

The staging folder holds cards.json {"cards": [...], "image_sources": {name: credit}}, images/<name>.webp
(from image_utils.save_webp) and audio/<key>.mp3 (from make_audio.py). Writes deck.json (cards sorted by
name), audio/, images/, audiosMap.ts, imagesMap.ts, <slug>.txt and image_sources.json in the same format as
the other decks. Card names must be unique across ALL decks: run check_new_words.py first.
Then link the deck in app/contexts/DeckContext.tsx, app/(tabs)/index.tsx and app/(tabs)/study.tsx.
"""
import json
import os
import shutil
import sys

from deck_utils import audio_keys, write_deck_json, write_map, write_name_list


def build(stage: str, deck_dir: str, slug: str, name: str) -> None:
    with open(os.path.join(stage, "cards.json"), encoding="utf-8") as f:
        data = json.load(f)
    cards = sorted(data["cards"], key=lambda c: c["name"])
    names = [c["name"] for c in cards]
    if len(set(names)) != len(names):
        sys.exit("duplicate card names")
    os.makedirs(os.path.join(deck_dir, "audio"), exist_ok=True)
    os.makedirs(os.path.join(deck_dir, "images"), exist_ok=True)

    akeys: list[str] = []
    for c in cards:
        shutil.copy(os.path.join(stage, "images", f"{c['name']}.webp"), os.path.join(deck_dir, "images"))
        for k in audio_keys(c):
            shutil.copy(os.path.join(stage, "audio", f"{k}.mp3"), os.path.join(deck_dir, "audio"))
            akeys.append(k)

    write_deck_json(os.path.join(deck_dir, "deck.json"), {"group": "Flashcard Inglese", "name": name, "slug": slug,
                                                          "cards": cards})
    write_map(os.path.join(deck_dir, "audiosMap.ts"), "audiosMap", "audio", akeys, ".mp3")
    write_map(os.path.join(deck_dir, "imagesMap.ts"), "imagesMap", "images", names, ".webp")
    write_name_list(os.path.join(deck_dir, f"{slug}.txt"), names)
    sources = {n: data["image_sources"][n] for n in names}
    with open(os.path.join(deck_dir, "image_sources.json"), "w", encoding="utf-8") as f:
        f.write(json.dumps(sources, indent=2, ensure_ascii=False, sort_keys=True) + "\n")
    print(f"{slug}: {len(cards)} cards, {len(akeys)} audio files")


def main() -> None:
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    build(*sys.argv[1:5])


if __name__ == "__main__":
    main()
