"""Check candidate words against ALL decks before adding them: exact card names, synonyms and similar names.

Usage: check_new_words.py <decks_dir> <words.txt>

decks_dir is app/data/decks; words.txt has one word per line. Prints a TSV line per word: the word, exact
matches (slug:name(name|syn)) or "-", and up to 6 card names that contain the word (e.g. fishing_rod and
fishing_pole share "fishing"). A word with any match must be dropped, or added as a synonym or UK/US twin.
"""
import sys

from deck_utils import all_cards


def norm(s: str) -> str:
    return s.lower().replace(" ", "_").replace("-", "_")


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    index: dict[str, list[tuple[str, str, str]]] = {}
    for slug, c in all_cards(sys.argv[1]):
        name = c["name"].lower()
        index.setdefault(name, []).append((slug, name, "name"))
        for syn in c.get("synonyms") or []:
            index.setdefault(norm(syn), []).append((slug, name, "syn"))
    with open(sys.argv[2], encoding="utf-8") as f:
        words = [line.strip() for line in f if line.strip()]
    for word in words:
        k = norm(word)
        hits = "; ".join(f"{s}:{n}({t})" for s, n, t in index.get(k, [])) or "-"
        parts = set(k.split("_"))
        similar = [n for n in index if n != k and (n.startswith(k + "_") or n.endswith("_" + k) or f"_{k}_" in n
                                                    or (len(parts) > 1 and parts & set(n.split("_")) - {"of", "the"}))]
        print(f"{word}\t{hits}\t{', '.join(similar[:6])}")


if __name__ == "__main__":
    main()
