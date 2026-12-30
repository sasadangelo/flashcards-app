"""Audit irregular verbs in all decks.

Usage: audit_irregular_verbs.py <decks_dir>

decks_dir is app/data/decks. Prints one line per problem:
MISSING_FORMS (category Irregular Verbs but no simple_past/past_participle), IRREGULAR_NOT_MARKED (an irregular
verb without its forms), FORMS_BUT_NOT_IRR_CAT (forms but not in Irregular Verbs) and DIFFERENT_FORMS (forms
that differ from the list below). IRREGULAR_NOT_MARKED is often a noun spelt like a verb (bear,
sink, ring): check those by hand.
"""
import sys

from deck_utils import all_cards

IRR = {
    "arise": ("Arose", "Arisen"), "awake": ("Awoke", "Awoken"), "be": ("Was/Were", "Been"), "bear": ("Bore", "Born"),
    "beat": ("Beat", "Beaten"), "become": ("Became", "Become"), "begin": ("Began", "Begun"), "bend": ("Bent", "Bent"),
    "bet": ("Bet", "Bet"), "bid": ("Bid", "Bid"), "bind": ("Bound", "Bound"), "bite": ("Bit", "Bitten"),
    "bleed": ("Bled", "Bled"), "blow": ("Blew", "Blown"), "break": ("Broke", "Broken"), "breed": ("Bred", "Bred"),
    "bring": ("Brought", "Brought"), "build": ("Built", "Built"), "burn": ("Burnt", "Burnt"), "burst": ("Burst", "Burst"),
    "buy": ("Bought", "Bought"), "cast": ("Cast", "Cast"), "catch": ("Caught", "Caught"), "choose": ("Chose", "Chosen"),
    "cling": ("Clung", "Clung"), "come": ("Came", "Come"), "cost": ("Cost", "Cost"), "creep": ("Crept", "Crept"),
    "cut": ("Cut", "Cut"), "deal": ("Dealt", "Dealt"), "dig": ("Dug", "Dug"), "dive": ("Dove", "Dived"),
    "do": ("Did", "Done"), "draw": ("Drew", "Drawn"), "dream": ("Dreamt", "Dreamt"), "drink": ("Drank", "Drunk"),
    "drive": ("Drove", "Driven"), "eat": ("Ate", "Eaten"), "fall": ("Fell", "Fallen"), "feed": ("Fed", "Fed"),
    "feel": ("Felt", "Felt"), "fight": ("Fought", "Fought"), "find": ("Found", "Found"), "flee": ("Fled", "Fled"),
    "fling": ("Flung", "Flung"), "fly": ("Flew", "Flown"), "forbid": ("Forbade", "Forbidden"),
    "forget": ("Forgot", "Forgotten"), "forgive": ("Forgave", "Forgiven"), "freeze": ("Froze", "Frozen"),
    "get": ("Got", "Got"), "give": ("Gave", "Given"), "go": ("Went", "Gone"), "grind": ("Ground", "Ground"),
    "grow": ("Grew", "Grown"), "hang": ("Hung", "Hung"), "have": ("Had", "Had"), "hear": ("Heard", "Heard"),
    "hide": ("Hid", "Hidden"), "hit": ("Hit", "Hit"), "hold": ("Held", "Held"), "hurt": ("Hurt", "Hurt"),
    "keep": ("Kept", "Kept"), "kneel": ("Knelt", "Knelt"), "knit": ("Knit", "Knit"), "know": ("Knew", "Known"),
    "lay": ("Laid", "Laid"), "lead": ("Led", "Led"), "lean": ("Leant", "Leant"), "leap": ("Leapt", "Leapt"),
    "learn": ("Learnt", "Learnt"), "leave": ("Left", "Left"), "lend": ("Lent", "Lent"), "let": ("Let", "Let"),
    "lie": ("Lay", "Lain"), "light": ("Lit", "Lit"), "lose": ("Lost", "Lost"), "make": ("Made", "Made"),
    "mean": ("Meant", "Meant"), "meet": ("Met", "Met"), "pay": ("Paid", "Paid"), "put": ("Put", "Put"),
    "quit": ("Quit", "Quit"), "read": ("Read", "Read"), "ride": ("Rode", "Ridden"), "ring": ("Rang", "Rung"),
    "rise": ("Rose", "Risen"), "run": ("Ran", "Run"), "saw": ("Sawed", "Sawn"), "say": ("Said", "Said"),
    "see": ("Saw", "Seen"), "seek": ("Sought", "Sought"), "sell": ("Sold", "Sold"), "send": ("Sent", "Sent"),
    "set": ("Set", "Set"), "sew": ("Sewed", "Sewn"), "shake": ("Shook", "Shaken"), "shine": ("Shone", "Shone"),
    "shoot": ("Shot", "Shot"), "show": ("Showed", "Shown"), "shrink": ("Shrank", "Shrunk"), "shut": ("Shut", "Shut"),
    "sing": ("Sang", "Sung"), "sink": ("Sank", "Sunk"), "sit": ("Sat", "Sat"), "sleep": ("Slept", "Slept"),
    "slide": ("Slid", "Slid"), "smell": ("Smelt", "Smelt"), "sow": ("Sowed", "Sown"), "speak": ("Spoke", "Spoken"),
    "speed": ("Sped", "Sped"), "spell": ("Spelt", "Spelt"), "spend": ("Spent", "Spent"), "spill": ("Spilt", "Spilt"),
    "spin": ("Spun", "Spun"), "spit": ("Spat", "Spat"), "split": ("Split", "Split"), "spoil": ("Spoilt", "Spoilt"),
    "spread": ("Spread", "Spread"), "spring": ("Sprang", "Sprung"), "stand": ("Stood", "Stood"),
    "steal": ("Stole", "Stolen"), "stick": ("Stuck", "Stuck"), "sting": ("Stung", "Stung"),
    "stink": ("Stank", "Stunk"), "strike": ("Struck", "Struck"), "swear": ("Swore", "Sworn"),
    "sweep": ("Swept", "Swept"), "swell": ("Swelled", "Swollen"), "swim": ("Swam", "Swum"),
    "swing": ("Swung", "Swung"), "take": ("Took", "Taken"), "teach": ("Taught", "Taught"), "tear": ("Tore", "Torn"),
    "tell": ("Told", "Told"), "think": ("Thought", "Thought"), "throw": ("Threw", "Thrown"),
    "understand": ("Understood", "Understood"), "wake": ("Woke", "Woken"), "wear": ("Wore", "Worn"),
    "weave": ("Wove", "Woven"), "weep": ("Wept", "Wept"), "win": ("Won", "Won"), "wind": ("Wound", "Wound"),
    "wring": ("Wrung", "Wrung"), "write": ("Wrote", "Written"), "forecast": ("Forecast", "Forecast"),
    "overcome": ("Overcame", "Overcome"), "undo": ("Undid", "Undone"), "withdraw": ("Withdrew", "Withdrawn"),
    "upset": ("Upset", "Upset"), "babysit": ("Babysat", "Babysat"), "broadcast": ("Broadcast", "Broadcast"),
}


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    for slug, c in all_cards(sys.argv[1]):
        n, cats = c["name"], c.get("categories", [])
        base = n.split("_")[0] if n.endswith(("_verb", "_v")) else n
        has = bool(c.get("simple_past")) and bool(c.get("past_participle"))
        if "Irregular Verbs" in cats and not has:
            print(f"MISSING_FORMS\t{slug}\t{n}\t{cats}")
        elif base in IRR and not has:
            print(f"IRREGULAR_NOT_MARKED\t{slug}\t{n}\t{cats}\t{c.get('front_note')}\t-> {IRR[base]}")
        elif has and "Irregular Verbs" not in cats:
            print(f"FORMS_BUT_NOT_IRR_CAT\t{slug}\t{n}\t{cats}")
        elif has and base in IRR and (c["simple_past"], c["past_participle"]) != IRR[base]:
            print(f"DIFFERENT_FORMS\t{slug}\t{n}\t{c['simple_past']}/{c['past_participle']}\tvs {IRR[base]}")


if __name__ == "__main__":
    main()
