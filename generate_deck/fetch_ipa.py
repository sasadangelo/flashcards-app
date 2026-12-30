"""Fetch the IPA of a list of words with add_ipa.get_ipa; resumes from the output file.

Usage: fetch_ipa.py <words.txt> <out.json>

words.txt has one word per line (a TSV line uses its first column); out.json is {word: ipa}. Words with no
IPA found are printed at the end, to fill in by hand.
"""
import json
import os
import sys

from add_ipa import get_ipa


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    src, out = sys.argv[1:3]
    done = json.load(open(out, encoding="utf-8")) if os.path.exists(out) else {}
    with open(src, encoding="utf-8") as f:
        words = [line.split("\t")[0].strip() for line in f if line.strip()]
    for word in words:
        if word in done:
            continue
        done[word] = get_ipa(word.replace("-", " ").replace("_", " "))
        with open(out, "w", encoding="utf-8") as f:
            json.dump(done, f, ensure_ascii=False, indent=1)
    print("missing:", [w for w, v in done.items() if not v])


if __name__ == "__main__":
    main()
