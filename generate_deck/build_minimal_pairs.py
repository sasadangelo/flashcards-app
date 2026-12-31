"""Build the minimal pair decks from the words of the vocabulary decks.

Usage: build_minimal_pairs.py <decks_dir> <out_dir>
Example: build_minimal_pairs.py ../app/data/decks ../app/data/minimal-pairs

Each pair gives two cards with the same front: one where you hear the first word, one where you hear the second.
Images and audio stay in the vocabulary decks: a card only points to them, and copies the IPA. Run the script again
after changing a pair, an IPA or a card name.
"""
import json
import os
import random
import sys

from deck_utils import all_cards, write_deck_json

GROUP = "Flashcard Inglese"

DECKS = [
    {
        "slug": "minimal-pairs-short-long-vowels",
        "name": "Vocali brevi e lunghe",
        "pairs": """
            eat/it sheep/ship seat/sit heel/hill peel/pill cheek/chick deep/dip reach/rich heat/hit leap/lip
            pool/pull
            cat/cut cap/cup hat/hut ankle/uncle bad/bud stamp/stump paddle/puddle
            pan/pen bad/bed band/bend pack/peck salary/celery
            cat/cart hat/heart pack/park match/march back/bark ant/aunt
            cut/cart duck/dark hut/heart bun/barn come/calm
            hut/hot nut/knot lung/long color/collar bus/boss cut/cot gulf/golf
        """,
    },
    {
        "slug": "minimal-pairs-diphthongs",
        "name": "Dittonghi e vocali difficili",
        "pairs": """
            ball/bowl saw/sew call/coal cork/coke corn/cone door/dough snore/snow cot/coat knot/note
            walk/work warm/worm torn/turn short/shirt board/bird store/stir four/fur
            fur/far burn/barn stir/star bird/bud burn/bun bird/bed turn/ten bird/beard
            pain/pen paper/pepper wait/wet sail/sell waist/west chase/chess braid/bread
            beer/bear ear/air cheer/chair pier/pear spear/spare
            bill/bell lift/left pick/peck hill/hell big/beg middle/medal knit/net
            couch/coach howl/hole
        """,
    },
    {
        "slug": "minimal-pairs-consonants",
        "name": "Consonanti",
        "pairs": """
            hair/air heart/art heat/eat hate/eight heel/eel hedge/edge high/eye hit/it hold/old howl/owl
            three/tree booth/boot thorn/torn mouth/mouse think/sink thick/sick path/pass moth/moss thin/fin
            death/deaf they/day
            sheep/cheap wash/watch cash/catch share/chair shop/chop shoe/chew
            vest/west vine/wine vet/wet veil/whale
            wing/win sing/sink wing/wink
            loose/lose race/raise face/phase
            seat/seed bat/bad cart/card pick/pig lock/log heart/hard bright/bride white/wide right/ride cup/cub
            beat/bead wheat/weed surf/serve
            year/ear
            thirteen/thirty fourteen/forty fifteen/fifty sixteen/sixty seventeen/seventy eighteen/eighty
            nineteen/ninety
        """,
    },
]

# Which card to use for a word, when more than one card has it: word -> card name
PREFERRED = {
    "back": "back_body",
    "day": "day_time",
    "lift": "lift_verb",
    "mouse": "mouse",
    "old": "old_person",
    "short": "short_length",
    "thin": "thin",
}


def find_card(cards: list[tuple[str, dict]], word: str) -> tuple[str, dict]:
    """Return (slug, card) of the only card for this word."""
    if word in PREFERRED:
        found = [(slug, c) for slug, c in cards if c["name"] == PREFERRED[word]]
    else:
        found = [(slug, c) for slug, c in cards if c["back"].lower() == word]
    if len(found) != 1:
        sys.exit(f"{word}: {len(found)} cards {[c['name'] for _, c in found]}, set PREFERRED")
    return found[0]


def build(deck: dict, cards: list[tuple[str, dict]]) -> dict:
    """Return the deck: every pair once with a random word to hear, then every pair with the other word."""
    rng = random.Random(deck["slug"])
    first, second = [], []
    for pair in deck["pairs"].split():
        words = pair.split("/")
        found = [find_card(cards, w) for w in words]
        if found[0][1]["ipa"] == found[1][1]["ipa"]:
            sys.exit(f"{pair}: same IPA")
        sides = [{"word": c["back"], "deck": slug, "name": c["name"]} for slug, c in found]
        two = [
            {
                "name": f"minimal_pair:{pair}:{words[i]}",
                "back": found[i][1]["back"],
                "ipa": found[i][1]["ipa"],
                "categories": ["Minimal Pair"],
                "pair": sides,
                "answer": i,
            }
            for i in (0, 1)
        ]
        rng.shuffle(two)
        first.append(two[0])
        second.append(two[1])
    return {"group": GROUP, "name": deck["name"], "slug": deck["slug"], "cards": first + second}


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    cards = all_cards(sys.argv[1])
    for deck in DECKS:
        built = build(deck, cards)
        folder = os.path.join(sys.argv[2], deck["slug"])
        os.makedirs(folder, exist_ok=True)
        write_deck_json(os.path.join(folder, "deck.json"), built)
        print(f"{deck['slug']}: {len(built['cards']) // 2} pairs, {len(built['cards'])} cards")


if __name__ == "__main__":
    main()
