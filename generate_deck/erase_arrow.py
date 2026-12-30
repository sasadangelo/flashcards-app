"""Remove a red arrow drawn by annotate.py, by inpainting the red pixels inside a box.

Usage: erase_arrow.py <in_dir> <out_dir> <boxes.json>

boxes.json is {word: [x1, y1, x2, y2]} on the 640 scale: only red pixels inside the box are removed, so red parts
of the drawing elsewhere are kept. Prefer annotate.py's clean backup when it exists; use this only when it does not.
Needs opencv-python.
"""
import json
import os
import sys

import cv2
import numpy as np


def erase(src_dir: str, out_dir: str, boxes: dict[str, list[int]]) -> None:
    """Inpaint the arrow of each word and save the result in out_dir."""
    os.makedirs(out_dir, exist_ok=True)
    for word, (x1, y1, x2, y2) in boxes.items():
        img = cv2.imread(os.path.join(src_dir, f"{word}.png"))
        b, g, r = [img[:, :, i].astype(int) for i in range(3)]
        red = ((r > 150) & (g < 110) & (b < 110) & (r - g > 90)).astype(np.uint8) * 255
        mask = np.zeros_like(red)
        mask[y1:y2, x1:x2] = red[y1:y2, x1:x2]
        mask = cv2.dilate(mask, np.ones((5, 5), np.uint8), iterations=2)
        fixed = cv2.inpaint(img, mask, 6, cv2.INPAINT_TELEA)
        cv2.imwrite(os.path.join(out_dir, f"{word}.png"), fixed)
        print(word, "pixels removed:", int(mask.sum() / 255))


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    with open(sys.argv[3], encoding="utf-8") as f:
        erase(sys.argv[1], sys.argv[2], json.load(f))


if __name__ == "__main__":
    main()
