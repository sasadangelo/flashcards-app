"""Create the gTTS audio for every card of a cards.json: the word, each synonym, the irregular plural and verb forms.

Usage: make_audio.py <cards.json> <audio_dir>

cards.json is either a list of cards or {"cards": [...]}. Existing files are kept, so the script can be rerun
after a network error.
"""
import json
import os
import sys

from deck_utils import audio_keys, tts


def main() -> None:
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        data = json.load(f)
    cards = data["cards"] if isinstance(data, dict) else data
    out = sys.argv[2]
    os.makedirs(out, exist_ok=True)
    jobs = {k: text for c in cards for k, text in audio_keys(c).items()}
    for k, text in jobs.items():
        tts(text, os.path.join(out, f"{k}.mp3"))
    print(f"audio: {len(jobs)} files in {out}")


if __name__ == "__main__":
    main()
