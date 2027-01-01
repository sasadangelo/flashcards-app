# Deck scripts

Scripts used to build the WordBuddy decks (decks 8 and 9 were made with this pipeline).
Run them from this folder, so they can import `deck_utils.py` and `image_utils.py`. Each script prints its usage when
run without arguments.

## Setup

- Python 3.12+ with `pillow`, `requests`, `python-dotenv`, `gtts`, `numpy` and, for `erase_arrow.py`,
  `opencv-python-headless`.
- `rsvg-convert` for SVG files (`brew install librsvg`).
- A `.env` file in this folder (git-ignored) with `PIXABAY_API_KEY` and `POLLINATIONS_API_KEY`. Never commit it.

## Deck rules

- Card names are unique across **all** decks: progress is saved per name.
- UK and US words are never synonyms. They are twin cards with the same image and note, a different back, and
  `region` set to `UK` or `US`.
- Irregular verbs have `simple_past` and `past_participle`.
- Irregular nouns have `plural` and the category `Irregular Nouns`, also when the plural is the same as the singular (deer, salmon). Use a list when two forms are correct (`["Dwarves", "Dwarfs"]`), and make the card singular (louse, not lice).
- Images: 640 x 640 WebP on white, simple cartoon style. No text, no flags, no real people.
- Every image source is credited in `app/(tabs)/copyright.tsx`. CC BY images also need the author.
- Order cards from easy to hard. The front note explains the word without using it. An arrow marks the part to
  look at when the picture shows more than the word.

## Pipeline

Work in a staging folder outside the app (e.g. `deck10-staging/`) with `cards.json`, `images/` and `audio/`.

1. **Choose the words.** `check_new_words.py ../app/data/decks words.txt` finds words already in a deck, as a
   name or a synonym, and similar names. Then run `audit_uk_us.py` and `audit_irregular_verbs.py` on the decks.
2. **Pixabay.** `pixabay_query.py .env queries.json out tag` builds a review sheet of 6 images per word.
   Choose one per word, then run `pixabay_finalize.py out/meta_tag.json choices.json staging/png .env`.
3. **Free sources** for the words that are still missing: `alt_query.py` (Openclipart, Wikimedia Commons,
   SVGRepo, free licences only), then `alt_finalize.py`.
4. **Drawing with PIL** when a few shapes are enough: `draw_simple.py` (examples: stop sign, protractor).
5. **AI** for the rest: `ai_gen.py .env prompts.json out flux.2-pro` (Pollinations, about 0.022 $ per image).
   Check every image for stray text.
6. **Review.** `review_sheets.py` and `grid_sheet.py` build sheets to check all images at once.
   `annotate.py` adds red arrows; keep a backup, because `erase_arrow.py` can only remove an arrow approximately.
7. **Convert** the PNGs with `image_utils.save_webp` into `staging/images/<name>.webp`.
8. **Audio and IPA.** `make_audio.py staging/cards.json staging/audio` creates the word, synonym and verb
   form audio. The voice is British (gTTS from Italy), so the IPA is British too: after step 9 run
   `gb_ipa.py ../app/data/decks <cache folder> --write`, which writes it on every card.
9. **Build.** `build_deck.py staging ../app/data/decks/<slug> <slug> "<deck name>"`, then
   `check_deck.py ../app/data/decks/<slug>`.
10. **Link the deck** in `constants/DeckData.ts` and `app/(tabs)/study.tsx`,
    and run `npx tsc --noEmit`.

To add cards to a deck that is already built, or to replace some of its images, use `add_cards.py`.

## Minimal pairs

`build_minimal_pairs.py ../app/data/decks ../app/data/minimal-pairs` builds the three minimal pair decks from the pairs
listed in the script. They have no images or audio of their own: each card points to the vocabulary cards. Run it
again after changing a pair, a card name or the IPA.

## Scripts

| Script | What it does |
|---|---|
| `deck_utils.py` | Shared helpers: audio keys, gTTS, map files, name list, reading all decks |
| `image_utils.py` | `fit_on_white` (crop and centre at 640 x 640) and `save_webp` |
| `pixabay_query.py`, `pixabay_finalize.py` | Pixabay search, review sheet and download |
| `alt_query.py`, `alt_finalize.py` | Openclipart, Wikimedia Commons and SVGRepo search and download |
| `ai_gen.py` | Pollinations image generation with review sheets |
| `draw_simple.py` | Simple PIL drawings |
| `annotate.py`, `erase_arrow.py` | Add or remove red arrows |
| `review_sheets.py`, `grid_sheet.py` | Contact sheets for review |
| `make_audio.py`, `gb_ipa.py` | Audio and British IPA |
| `fetch_ipa.py`, `add_ipa.py` | Old IPA source, mixed accents and some errors: use `gb_ipa.py` |
| `build_minimal_pairs.py` | Build the minimal pair decks |
| `build_deck.py`, `add_cards.py` | Build a deck folder, or add cards to one |
| `check_new_words.py`, `audit_uk_us.py`, `audit_irregular_verbs.py`, `check_deck.py`, `check_duplicates.py` | Checks |
