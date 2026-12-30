"""Audit UK/US word pairs in all decks.

Usage: audit_uk_us.py <decks_dir>

decks_dir is app/data/decks. For each known (UK, US) pair found in the decks, prints where each word is a card
or a synonym; then lists every card that has a region. Rule: UK and US words are never synonyms. They are twin
cards with the same image and note, a different back, and region "UK" or "US".
"""
import sys

from deck_utils import all_cards

PAIRS = [  # (UK, US)
    ("flat", "apartment"), ("lift", "elevator"), ("sofa", "couch"), ("grey", "gray"), ("garden", "yard"),
    ("holiday", "vacation"), ("rubber", "eraser"), ("trousers", "pants"), ("university", "college"),
    ("biscuit", "cookie"), ("sweets", "candy"), ("chips", "fries"), ("crisps", "chips"), ("lorry", "truck"),
    ("pavement", "sidewalk"), ("rubbish", "trash"), ("bin", "trash can"), ("mum", "mom"), ("football", "soccer"),
    ("film", "movie"), ("nappy", "diaper"), ("tap", "faucet"), ("torch", "flashlight"), ("dummy", "pacifier"),
    ("dungarees", "overalls"), ("plough", "plow"), ("cotton bud", "cotton swab"), ("petrol", "gasoline"),
    ("petrol station", "gas station"), ("car park", "parking lot"), ("zebra crossing", "crosswalk"),
    ("underground", "subway"), ("centre", "center"), ("bookshop", "bookstore"), ("postcode", "zip code"),
    ("driving licence", "driver's license"), ("draughts", "checkers"), ("car hire", "car rental"),
    ("motorway", "highway"), ("aubergine", "eggplant"), ("courgette", "zucchini"), ("rocket", "arugula"),
    ("coriander", "cilantro"), ("jumper", "sweater"), ("trainers", "sneakers"), ("waistcoat", "vest"),
    ("vest", "undershirt"), ("pyjamas", "pajamas"), ("queue", "line"), ("autumn", "fall"), ("post", "mail"),
    ("postman", "mailman"), ("postbox", "mailbox"), ("mobile phone", "cell phone"), ("mobile", "cellphone"),
    ("taxi", "cab"), ("chemist", "pharmacy"), ("shop", "store"), ("cinema", "movie theater"), ("theatre", "theater"),
    ("colour", "color"), ("jewellery", "jewelry"), ("aeroplane", "airplane"), ("tyre", "tire"), ("pram", "stroller"),
    ("cooker", "stove"), ("cupboard", "closet"), ("wardrobe", "closet"), ("bonnet", "hood"), ("boot", "trunk"),
    ("windscreen", "windshield"), ("indicator", "turn signal"), ("number plate", "license plate"),
    ("roundabout", "traffic circle"), ("lollipop", "lollipop"), ("ice lolly", "popsicle"), ("jelly", "jello"),
    ("jam", "jelly"), ("sellotape", "scotch tape"), ("plaster", "band-aid"), ("dustbin", "garbage can"),
    ("rubbish", "garbage"), ("mobile home", "trailer"), ("caravan", "trailer"), ("flannel", "washcloth"),
    ("kerb", "curb"), ("tin", "can"), ("tin opener", "can opener"), ("bill", "check"), ("holiday", "vacation"),
    ("maths", "math"), ("timetable", "schedule"), ("fringe", "bangs"), ("hoover", "vacuum cleaner"),
    ("estate agent", "realtor"), ("crossroads", "intersection"), ("ground floor", "first floor"),
    ("dressing gown", "bathrobe"), ("braces", "suspenders"), ("handbag", "purse"), ("purse", "wallet"),
    ("full stop", "period"), ("fizzy drink", "soda"), ("candy floss", "cotton candy"), ("doughnut", "donut"),
    ("mince", "ground beef"), ("porridge", "oatmeal"), ("sweetcorn", "corn"), ("tomato sauce", "ketchup"),
    ("grill", "broiler"), ("freezer", "freezer"), ("washing-up liquid", "dish soap"), ("hob", "stovetop"),
    ("drawing pin", "thumbtack"), ("rubber band", "rubber band"), ("skipping rope", "jump rope"),
    ("see-saw", "teeter-totter"), ("roller skates", "roller skates"), ("lolly", "popsicle"), ("anorak", "parka"),
    ("plait", "braid"), ("fortnight", "two weeks"), ("aluminium", "aluminum"), ("moustache", "mustache"),
    ("cheque", "check"), ("programme", "program"), ("tram", "streetcar"), ("railway", "railroad"),
    ("carriage", "railroad car"), ("goods train", "freight train"), ("return ticket", "round-trip ticket"),
    ("single ticket", "one-way ticket"), ("lay-by", "rest area"), ("petrol tank", "gas tank"), ("pub", "bar"),
]


def norm(s: str) -> str:
    return s.lower().replace(" ", "_").replace("-", "_").replace("'", "")


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    cards: dict[str, list[tuple[str, str, str | None]]] = {}
    syn_of: dict[str, list[tuple[str, str, str | None]]] = {}
    for slug, c in all_cards(sys.argv[1]):
        cards.setdefault(norm(c["back"]), []).append((slug, c["name"], c.get("region")))
        for s in c.get("synonyms") or []:
            syn_of.setdefault(norm(s), []).append((slug, c["name"], c.get("region")))
    for uk, us in PAIRS:
        a, b = norm(uk), norm(us)
        ca, cb, sa, sb = cards.get(a), cards.get(b), syn_of.get(a), syn_of.get(b)
        if ca or cb or sa or sb:
            print(f"{uk:18} / {us:18} | UK card {ca or '-'} syn {sa or '-'} | US card {cb or '-'} syn {sb or '-'}")
    print("--- cards with region")
    for entries in cards.values():
        for slug, n, region in entries:
            if region:
                print(region, slug, n)


if __name__ == "__main__":
    main()
