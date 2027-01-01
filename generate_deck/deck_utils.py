"""Shared helpers for building deck folders: audio keys, gTTS audio, map files and the name list."""
import glob
import json
import os
import time

from gtts import gTTS

NAMES_PER_LINE = 20


def audio_keys(card: dict) -> dict[str, str]:
    """Return {audio key: text to speak} for every audio file the app can ask for on this card."""
    name = card["name"]
    keys = {name: card["back"]}
    for syn in card.get("synonyms") or []:
        keys[f"{name}_{syn}".lower()] = syn
    plural = card.get("plural") or []
    for form in [plural] if isinstance(plural, str) else plural:
        keys[f"{name}_{form}".lower()] = form
    if card.get("simple_past") and card.get("past_participle"):
        keys[f"{name}_{card['simple_past']}_simple".lower()] = card["simple_past"]
        keys[f"{name}_{card['past_participle']}_participle".lower()] = card["past_participle"]
    return keys


def tts(text: str, path: str, retries: int = 5) -> None:
    """Save British English gTTS audio to path, unless the file exists; retry on network errors."""
    if os.path.exists(path):
        return
    for attempt in range(retries):
        try:
            gTTS(text=text, lang="en", tld="co.uk", slow=False).save(path)
            return
        except Exception as e:  # gTTS raises several error types on network failures
            print(f"retry {attempt} {path}: {e}")
            time.sleep(5)
    raise RuntimeError(f"audio failed: {path}")


def write_map(path: str, var: str, folder: str, keys: list[str], ext: str) -> None:
    """Write audiosMap.ts or imagesMap.ts with quoted keys and 2-space indent."""
    lines = [f"export const {var}: {{ [key: string]: any }} = {{"]
    lines += [f"  \"{k}\": require('./{folder}/{k}{ext}')," for k in keys]
    lines.append("};")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")


def write_deck_json(path: str, deck: dict) -> None:
    with open(path, "w", encoding="utf-8") as f:
        f.write(json.dumps(deck, indent=2, ensure_ascii=False) + "\n")


def write_name_list(path: str, names: list[str]) -> None:
    """Write <slug>.txt: 20 names per line, each line ending with a comma."""
    with open(path, "w", encoding="utf-8") as f:
        for i in range(0, len(names), NAMES_PER_LINE):
            f.write(",".join(names[i : i + NAMES_PER_LINE]) + ",\n")


def all_cards(decks_dir: str) -> list[tuple[str, dict]]:
    """Return (slug, card) for every card of every deck under decks_dir (app/data/decks)."""
    out = []
    for path in sorted(glob.glob(os.path.join(decks_dir, "*", "deck.json"))):
        slug = os.path.basename(os.path.dirname(path))
        with open(path, encoding="utf-8") as f:
            out += [(slug, c) for c in json.load(f)["cards"]]
    return out
