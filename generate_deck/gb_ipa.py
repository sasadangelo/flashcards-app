"""Write the British IPA of every card: the deck audio (gTTS from Italy) is British.

Usage: gb_ipa.py <decks_dir> <dict_dir> [--write]

dict_dir is a cache folder outside the repository: the dictionaries are downloaded there the first time.
Sources: Britfone (MIT) first, then ipa-dict en_UK (MIT). Words in neither, and words with more than one
pronunciation, are in OVERRIDES (by word) and CARD_OVERRIDES (by card name). deck.json has the bare symbols: the
app adds the slashes. Without --write the script only prints TSV: card, word, old IPA, new IPA.
"""
import glob
import json
import os
import re
import sys
from collections.abc import Iterator

import requests

SOURCES = {
    "britfone.csv": "https://cdn.jsdelivr.net/gh/JoseLlarena/Britfone@master/britfone.main.3.0.1.csv",
    "en_UK.txt": "https://cdn.jsdelivr.net/gh/open-dict-data/ipa-dict@master/data/en_UK.txt",
}
VOWEL = re.compile(r"aɪə|aʊə|aɪ|aʊ|eɪ|əʊ|ɔɪ|ɪə|eə|ʊə|ɑː|ɔː|ɜː|iː|uː|[æeɪʊʌɒəiu]")
ONSETS = set(
    "pr pl pj br bl bj tr tw tj dr dw dj kr kl kw kj ɡr ɡl ɡw fr fl fj θr ʃr hj mj nj vj sp st sk sm sn sl sw "
    "spr spl spj str stj skr skw skj tʃ dʒ".split()
)

# Final IPA of whole words
OVERRIDES = {
    # More than one pronunciation
    "adult": "ˈædʌlt", "blueberry": "ˈbluːbəri", "bouquet": "buˈkeɪ", "bow": "bəʊ", "broccoli": "ˈbrɒkəli",
    "buffet": "ˈbʊfeɪ", "camera": "ˈkæmərə", "can": "kæn", "close": "kləʊz", "clothes": "kləʊðz",
    "copenhagen": "ˌkəʊpənˈheɪɡən", "desert": "ˈdezət", "document": "ˈdɒkjʊmənt", "exit": "ˈeksɪt",
    "family": "ˈfæməli", "february": "ˈfebruəri", "garage": "ˈɡærɑːʒ", "government": "ˈɡʌvənmənt",
    "graduate": "ˈɡrædʒuət", "hello": "həˈləʊ", "in": "ɪn", "inside": "ˌɪnˈsaɪd", "into": "ˈɪntuː", "it": "ɪt",
    "lead": "liːd", "marshmallow": "ˌmɑːʃˈmæləʊ", "of": "ɒv", "often": "ˈɒfən", "opera": "ˈɒpərə",
    "outside": "ˌaʊtˈsaɪd", "poor": "pɔː", "present": "ˈprezənt", "project": "ˈprɒdʒekt",
    "raspberry": "ˈrɑːzbəri", "resume": "ˈrezəmeɪ", "row": "rəʊ", "samurai": "ˈsæmʊraɪ",
    "sometimes": "ˈsʌmtaɪmz", "subject": "ˈsʌbdʒɪkt", "survey": "ˈsɜːveɪ", "tear": "tɪə",
    "television": "ˈtelɪvɪʒən", "the": "ðə", "to": "tuː", "tournament": "ˈtʊənəmənt", "wind": "wɪnd",
    "you": "juː", "zebra": "ˈzebrə", "always": "ˈɔːlweɪz", "buoy": "bɔɪ", "lever": "ˈliːvə",
    "monday": "ˈmʌndeɪ", "tuesday": "ˈtjuːzdeɪ", "wednesday": "ˈwenzdeɪ", "thursday": "ˈθɜːzdeɪ",
    "friday": "ˈfraɪdeɪ", "saturday": "ˈsætədeɪ", "sunday": "ˈsʌndeɪ", "yesterday": "ˈjestədeɪ",
    "thirteen": "ˌθɜːˈtiːn", "fourteen": "ˌfɔːˈtiːn", "fifteen": "ˌfɪfˈtiːn", "sixteen": "ˌsɪksˈtiːn",
    "seventeen": "ˌsevənˈtiːn", "eighteen": "ˌeɪˈtiːn", "nineteen": "ˌnaɪnˈtiːn",
    # Wrong or odd in the dictionaries
    "abacus": "ˈæbəkəs", "archaeologist": "ˌɑːkiˈɒlədʒɪst", "arugula": "əˈruːɡjələ", "azalea": "əˈzeɪliə",
    "azure": "ˈæʒə", "bookcase": "ˈbʊkkeɪs", "burrito": "bəˈriːtəʊ", "camellia": "kəˈmiːliə",
    "cannoli": "kəˈnəʊli", "castanets": "ˌkæstəˈnets", "caveman": "ˈkeɪvmæn", "caviar": "ˈkæviɑː",
    "chauffeur": "ˈʃəʊfə", "chrysanthemum": "krɪˈsænθəməm", "constellation": "ˌkɒnstəˈleɪʃən",
    "colander": "ˈkʌləndə", "courgette": "kɔːˈʒet", "decagon": "ˈdekəɡən", "dromedary": "ˈdrɒmədəri",
    "dungarees": "ˌdʌŋɡəˈriːz", "extinguisher": "ɪkˈstɪŋɡwɪʃə", "ferret": "ˈferɪt", "flamingo": "fləˈmɪŋɡəʊ",
    "gazebo": "ɡəˈziːbəʊ", "glacier": "ˈɡlæsiə", "gondola": "ˈɡɒndələ", "granddaughter": "ˈɡrændɔːtə",
    "greengrocer": "ˈɡriːnɡrəʊsə", "greengrocer's": "ˈɡriːnɡrəʊsəz", "gymnastics": "dʒɪmˈnæstɪks",
    "hazelnut": "ˈheɪzəlnʌt", "headrest": "ˈhedrest", "icosahedron": "ˌaɪkɒsəˈhiːdrən", "iguana": "ɪˈɡwɑːnə",
    "kangaroo": "ˌkæŋɡəˈruː", "lasagna": "ləˈzænjə", "launderette": "ˌlɔːndəˈret", "magician": "məˈdʒɪʃən",
    "mantis": "ˈmæntɪs", "mimosa": "mɪˈməʊzə", "monocle": "ˈmɒnəkəl", "octahedron": "ˌɒktəˈhiːdrən",
    "opossum": "əˈpɒsəm", "overalls": "ˈəʊvərɔːlz", "overpass": "ˈəʊvəpɑːs", "pagoda": "pəˈɡəʊdə",
    "papaya": "pəˈpaɪə", "peony": "ˈpiːəni", "persimmon": "pəˈsɪmən", "dodecahedron": "ˌdəʊdekəˈhiːdrən",
    "physiotherapist": "ˌfɪziəʊˈθerəpɪst", "pillowcase": "ˈpɪləʊkeɪs", "pomegranate": "ˈpɒmɪɡrænɪt",
    "poinsettia": "ˌpɔɪnˈsetiə", "salami": "səˈlɑːmi", "scaffolding": "ˈskæfəldɪŋ", "stingray": "ˈstɪŋreɪ",
    "autograph": "ˈɔːtəɡrɑːf", "tapir": "ˈteɪpə", "tetrahedron": "ˌtetrəˈhiːdrən", "thermostat": "ˈθɜːməstæt",
    "thumbtack": "ˈθʌmtæk", "tortilla": "tɔːˈtiːə", "electrician": "ɪˌlekˈtrɪʃən", "yogurt": "ˈjɒɡət",
    "attendant": "əˈtendənt", "asparagus": "əˈspærəɡəs", "ballerina": "ˌbæləˈriːnə",
    "barista": "bəˈriːstə", "sombrero": "sɒmˈbreərəʊ", "submarine": "ˌsʌbməˈriːn", "eggplant": "ˈeɡplɑːnt",
    "zookeeper": "ˈzuːkiːpə", "zucchini": "zuˈkiːni", "coyote": "kaɪˈəʊti", "tuxedo": "tʌkˈsiːdəʊ",
    "clarinet": "ˌklærəˈnet", "tambourine": "ˌtæmbəˈriːn", "trampoline": "ˈtræmpəliːn", "trombone": "trɒmˈbəʊn",
    "talkie": "ˈtɔːki", "lamppost": "ˈlæmppəʊst", "mayonnaise": "ˌmeɪəˈneɪz", "clothesline": "ˈkləʊðzlaɪn",
    "tricycle": "ˈtraɪsɪkəl", "opener": "ˈəʊpənə", "pasture": "ˈpɑːstʃə", "pistachio": "pɪˈstæʃiəʊ",
    "pianist": "ˈpiːənɪst", "pizzeria": "ˌpiːtsəˈriːə", "strudel": "ˈstruːdəl", "fishmonger": "ˈfɪʃmʌŋɡə",
    "sphinx": "sfɪŋks", "hostess": "ˈhəʊstes", "comedian": "kəˈmiːdiən", "meteor": "ˈmiːtiə",
    "karaoke": "ˌkæriˈəʊki", "oleander": "ˌəʊliˈændə", "domino": "ˈdɒmɪnəʊ", "chandelier": "ˌʃændəˈlɪə",
    "kiosk": "ˈkiːɒsk", "hitchhiker": "ˈhɪtʃhaɪkə", "beijing": "beɪˈdʒɪŋ", "booth": "buːð",
    "aeroplane": "ˈeərəpleɪn", "lantern": "ˈlæntən", "jaguar": "ˈdʒæɡjuə", "eucalyptus": "ˌjuːkəˈlɪptəs",
    "magazine": "ˌmæɡəˈziːn", "drawer": "drɔː", "drawers": "drɔːz", "usually": "ˈjuːʒuəli",
    "croissant": "ˈkwæsɒŋ", "uranus": "ˈjʊərənəs", "massage": "ˈmæsɑːʒ", "saucepan": "ˈsɔːspən",
    "orangutan": "ɔːˈræŋətæn", "vase": "vɑːz", "accelerator": "əkˈseləreɪtə", "violin": "ˌvaɪəˈlɪn",
    "amphitheater": "ˈæmfɪθɪətə", "amphitheatre": "ˈæmfɪθɪətə", "plait": "plæt", "reindeer": "ˈreɪndɪə",
    "ninja": "ˈnɪndʒə", "moustache": "məˈstɑːʃ", "superhero": "ˈsuːpəhɪərəʊ", "tokyo": "ˈtəʊkiəʊ",
    "radio": "ˈreɪdiəʊ", "embryo": "ˈembriəʊ", "korea": "kəˈrɪə",
    # In neither dictionary
    "centimeter": "ˈsentɪmiːtə", "atm": "ˌeɪtiːˈem", "butcher's": "ˈbʊtʃəz", "café": "ˈkæfeɪ",
    "cleaner's": "ˈkliːnəz", "eyepatch": "ˈaɪpætʃ", "fishmonger's": "ˈfɪʃmʌŋɡəz", "florist's": "ˈflɒrɪsts",
    "gps": "ˌdʒiːpiːˈes", "jeweller's": "ˈdʒuːələz", "minotaur": "ˈmaɪnətɔː", "newsagent's": "ˈnjuːzeɪdʒənts",
    "optician's": "ɒpˈtɪʃənz", "placemat": "ˈpleɪsmæt", "plow": "plaʊ", "satnav": "ˈsætnæv",
    "stationer's": "ˈsteɪʃənəz", "tobacconist's": "təˈbækənɪsts", "treehouse": "ˈtriːhaʊs", "walkie": "ˈwɔːki",
    "livingroom": "ˈlɪvɪŋruːm", "claus": "klɔːz", "aquarius": "əˈkweəriəs", "aries": "ˈeəriːz",
    "brasilia": "brəˈzɪliə", "capricorn": "ˈkæprɪkɔːn", "dodecagon": "dəʊˈdekəɡən", "gemini": "ˈdʒemɪnaɪ",
    "nonagon": "ˈnɒnəɡən", "pisces": "ˈpaɪsiːz", "sagittarius": "ˌsædʒɪˈteəriəs", "scorpio": "ˈskɔːpiəʊ",
    "seoul": "səʊl", "virgo": "ˈvɜːɡəʊ", "clothespin": "ˈkləʊðzpɪn", "ferris": "ˈferɪs", "frisbee": "ˈfrɪzbi",
    "hoodie": "ˈhʊdi", "pinecone": "ˈpaɪnkəʊn", "popsicle": "ˈpɒpsɪkəl", "boxe": "bɒks", "cd": "ˌsiːˈdiː",
    "diy": "ˌdiːaɪˈwaɪ", "dvd": "ˌdiːviːˈdiː", "hairdryier": "ˈheədraɪə", "keychain": "ˈkiːtʃeɪn",
    "bamboo": "ˌbæmˈbuː", "bedsheet": "ˈbedʃiːt", "chili": "ˈtʃɪli", "dna": "ˌdiːenˈeɪ", "mrs": "ˈmɪsɪz",
    "ornament": "ˈɔːnəmənt", "overcast": "ˌəʊvəˈkɑːst", "taurus": "ˈtɔːrəs", "mustache": "məˈstɑːʃ",
}  # fmt: skip
CARD_OVERRIDES = {"tshirt": "ˈtiːʃɜːt", "x_ray": "ˈeksreɪ", "yo_yo": "ˈjəʊjəʊ", "walkie_talkie": "ˌwɔːkiˈtɔːki"}


def load(folder: str) -> Iterator[dict[str, str]]:
    """Yield the two dictionaries as {word: raw IPA}, Britfone first; keep the first entry of a word."""
    os.makedirs(folder, exist_ok=True)
    for name, url in SOURCES.items():
        path = os.path.join(folder, name)
        if not os.path.exists(path):
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            with open(path, "w", encoding="utf-8") as f:
                f.write(response.text)
        words: dict[str, str] = {}
        with open(path, encoding="utf-8") as f:
            for line in f:
                word, _, ipa = line.rstrip("\n").partition(", " if name.endswith("csv") else "\t")
                word = re.sub(r"\(\d+\)", "", word).lower()
                if name.endswith("csv"):
                    ipa = ipa.replace("ɐ", "ʌ")
                else:
                    ipa = ipa.split(",")[0].strip("/ ").replace("ɐ", "ə")
                words.setdefault(word, ipa.replace(" ", ""))
        yield words


def normalise(raw: str) -> str:
    """Use learner's dictionary symbols and put the stress mark before the syllable, not before the vowel."""
    for old, new in (("ɹ", "r"), ("g", "ɡ"), ("ɛ", "e"), ("ˈiə", "ˈɪə")):
        raw = raw.replace(old, new)
    raw = re.sub(r"(?<![ˈˌaeɔ])ɪə(?=$|[nmlstdz])", "iə", raw)  # weak ending: comedian, bacteria
    marks, plain = {}, ""
    for ch in raw:
        if ch in "ˈˌ":
            marks[len(plain)] = ch
        else:
            plain += ch
    vowels = [(m.start(), m.end()) for m in VOWEL.finditer(plain)]
    if len(vowels) < 2:
        return plain
    primary = min((i for i, mark in marks.items() if mark == "ˈ"), default=0)
    placed = {}
    for i, mark in marks.items():
        if mark == "ˌ" and i > primary:
            continue
        floor = max((end for _, end in vowels if end <= i), default=0)
        start = i
        while start > floor and (
            floor == 0 or (start == i and plain[start - 1] != "ŋ") or plain[start - 1 : i] in ONSETS
        ):
            start -= 1
        placed[start] = mark
    return "".join(placed.get(i, "") + ch for i, ch in enumerate(plain))


def card_ipa(card: dict, dictionaries: list[dict[str, str]]) -> tuple[str, list[str]]:
    """Return the IPA of the card and the words that are missing from every source."""
    if card["name"] in CARD_OVERRIDES:
        return CARD_OVERRIDES[card["name"]], []
    parts, missing = [], []
    for word in (w for w in re.split(r"[\s\-]+", card["back"].lower()) if w):
        raw = next((d[word] for d in dictionaries if word in d), None)
        if word in OVERRIDES:
            parts.append(OVERRIDES[word])
        elif raw:
            parts.append(normalise(raw))
        else:
            missing.append(word)
    return " ".join(parts), missing


def main() -> None:
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    dictionaries = list(load(sys.argv[2]))
    missing = []
    for path in sorted(glob.glob(os.path.join(sys.argv[1], "*", "deck.json"))):
        with open(path, encoding="utf-8") as f:
            deck = json.load(f)
        for card in deck["cards"]:
            ipa, unknown = card_ipa(card, dictionaries)
            missing += unknown
            if unknown:
                continue
            print(card["name"], card["back"], card["ipa"], ipa, sep="\t")
            card["ipa"] = ipa
        if "--write" in sys.argv:
            with open(path, "w", encoding="utf-8") as f:
                f.write(json.dumps(deck, indent=2, ensure_ascii=False) + "\n")
    print("missing:", missing, file=sys.stderr)


if __name__ == "__main__":
    main()
