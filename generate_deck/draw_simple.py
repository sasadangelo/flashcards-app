"""Draw simple flashcard images with PIL, when a few shapes are enough (no text, white background, 640 x 640).

Usage: draw_simple.py <out_dir> [name ...]

Draws <out_dir>/<name>.png for the named drawings, or all of them. The drawings made for deck 9 are kept as
examples to copy: stop_sign, street_sign, protractor, party_hat, bath_mat, birthday_card. Each function draws
on a canvas SS times larger and the image is scaled down when saved, for smooth edges. To add one, write a
function that returns the large image and add it to DRAWINGS.
"""
import math
import os
import sys
from collections.abc import Callable

import numpy as np
from PIL import Image, ImageDraw

SS = 4  # supersampling factor
W = 640 * SS
OUTLINE = (30, 30, 30)


def s(v: float) -> int:
    """Scale a coordinate given on the 640 grid to the supersampled canvas."""
    return int(v * SS)


def canvas() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    img = Image.new("RGB", (W, W), "white")
    return img, ImageDraw.Draw(img)


def pole(d: ImageDraw.ImageDraw, x: float, top: float, bottom: float) -> None:
    d.rounded_rectangle([s(x - 14), s(top), s(x + 14), s(bottom)], radius=s(6), fill=(150, 155, 165), outline=OUTLINE, width=s(5))
    d.ellipse([s(x - 70), s(bottom - 18), s(x + 70), s(bottom + 18)], fill=(200, 200, 200), outline=OUTLINE, width=s(5))


def stop_sign() -> Image.Image:
    im = Image.new("RGB", (W, W), "white")
    d = ImageDraw.Draw(im)
    pole(d, 320, 300, 600)
    cx, cy = 320, 250
    for r, col in ((205, OUTLINE), (198, (255, 255, 255)), (178, (215, 30, 35))):
        pts = [(s(cx + r * math.cos(math.radians(22.5 + 45 * k))), s(cy + r * math.sin(math.radians(22.5 + 45 * k)))) for k in range(8)]
        d.polygon(pts, fill=col)
    return im


def street_sign() -> Image.Image:
    im = Image.new("RGB", (W, W), "white")
    d = ImageDraw.Draw(im)
    pole(d, 320, 150, 600)
    # back blade (seen at an angle) and front blade
    d.polygon([(s(250), s(120)), (s(420), s(70)), (s(420), s(130)), (s(250), s(180))], fill=(0, 110, 60), outline=OUTLINE, width=s(5))
    d.rounded_rectangle([s(110), s(185), s(530), s(275)], radius=s(12), fill=(0, 130, 70), outline=OUTLINE, width=s(6))
    d.rounded_rectangle([s(124), s(199), s(516), s(261)], radius=s(8), outline=(255, 255, 255), width=s(5))
    for x0, x1 in ((165, 300), (320, 475)):
        d.rounded_rectangle([s(x0), s(222), s(x1), s(238)], radius=s(8), fill=(255, 255, 255))
    d.rounded_rectangle([s(296), s(140), s(344), s(185)], radius=s(6), fill=(150, 155, 165), outline=OUTLINE, width=s(5))
    return im


def protractor() -> Image.Image:
    img, d = canvas()
    cx, cy, r = W // 2, int(W * 0.66), int(W * 0.42)
    band = int(r * 0.08)
    # transparent-looking blue body: half disc with base strip
    d.pieslice([cx - r, cy - r, cx + r, cy + r], 180, 360, fill=(190, 225, 245), outline=(40, 110, 170), width=5 * SS)
    d.rectangle([cx - r, cy, cx + r, cy + band], fill=(190, 225, 245), outline=(40, 110, 170), width=5 * SS)
    ri = int(r * 0.45)
    d.pieslice([cx - ri, cy - ri, cx + ri, cy + ri], 180, 360, fill="white", outline=(40, 110, 170), width=4 * SS)
    # tick marks every degree, longer every 5 and 10
    for deg in range(0, 181):
        a = math.radians(180 + deg)
        ln = r * (0.16 if deg % 10 == 0 else 0.10 if deg % 5 == 0 else 0.05)
        x1, y1 = cx + (r - 2 * SS) * math.cos(a), cy + (r - 2 * SS) * math.sin(a)
        x2, y2 = cx + (r - ln) * math.cos(a), cy + (r - ln) * math.sin(a)
        d.line([x1, y1, x2, y2], fill=(20, 50, 90), width=(3 if deg % 10 == 0 else 2) * SS)
    # small dots instead of numbers on the 10-degree marks
    for deg in range(0, 181, 10):
        a = math.radians(180 + deg)
        x, y = cx + r * 0.74 * math.cos(a), cy + r * 0.74 * math.sin(a)
        d.ellipse([x - 5 * SS, y - 5 * SS, x + 5 * SS, y + 5 * SS], fill=(20, 50, 90))
    # centre mark
    d.line([cx, cy - 18 * SS, cx, cy + band], fill=(20, 50, 90), width=3 * SS)
    d.line([cx - 18 * SS, cy, cx + 18 * SS, cy], fill=(20, 50, 90), width=3 * SS)
    return img


def party_hat() -> Image.Image:
    img, d = canvas()
    tip, bl, br = (W // 2, int(W * 0.14)), (int(W * 0.25), int(W * 0.80)), (int(W * 0.75), int(W * 0.80))
    d.polygon([tip, bl, br], fill=(250, 90, 140))
    # diagonal stripes clipped to the cone via a mask
    stripes = Image.new("RGB", (W, W), (255, 210, 60))
    mask = Image.new("L", (W, W), 0)
    md = ImageDraw.Draw(mask)
    for k in range(-W, 2 * W, 60 * SS):
        md.polygon([(k, W), (k + 25 * SS, W), (k + 25 * SS + W, 0), (k + W, 0)], fill=255)
    cone = Image.new("L", (W, W), 0)
    ImageDraw.Draw(cone).polygon([tip, bl, br], fill=255)
    img.paste(stripes, (0, 0), Image.fromarray(np.minimum(np.array(mask), np.array(cone))))
    d = ImageDraw.Draw(img)
    d.polygon([tip, bl, br], outline=(120, 30, 70), width=5 * SS)
    # confetti dots
    for (x, y, c) in [(0.45, 0.45, (60, 170, 230)), (0.55, 0.60, (90, 200, 120)), (0.40, 0.68, (60, 170, 230)),
                      (0.58, 0.38, (90, 200, 120)), (0.62, 0.72, (60, 170, 230))]:
        rr = 14 * SS
        d.ellipse([x * W - rr, y * W - rr, x * W + rr, y * W + rr], fill=c)
    # fluffy brim and pompom
    for i in range(9):
        x = bl[0] + (br[0] - bl[0]) * i / 8
        rr = 34 * SS
        d.ellipse([x - rr, bl[1] - rr, x + rr, bl[1] + rr], fill=(255, 255, 255), outline=(200, 200, 210), width=3 * SS)
    rr = 50 * SS
    d.ellipse([tip[0] - rr, tip[1] - rr, tip[0] + rr, tip[1] + rr], fill=(255, 210, 60), outline=(200, 140, 20), width=4 * SS)
    return img


def bath_mat() -> Image.Image:
    img = Image.new("RGB", (W, W), "white")
    d = ImageDraw.Draw(img)
    x1, y1, x2, y2 = 0.16 * W, 0.30 * W, 0.84 * W, 0.74 * W
    # fringe
    for i in range(0, 34):
        x = x1 + 20 * SS + (x2 - x1 - 40 * SS) * i / 33
        d.line([x, y1 - 26 * SS, x, y1], fill=(120, 170, 210), width=4 * SS)
        d.line([x, y2, x, y2 + 26 * SS], fill=(120, 170, 210), width=4 * SS)
    d.rounded_rectangle([x1, y1, x2, y2], radius=40 * SS, fill=(150, 200, 235), outline=(70, 130, 180), width=6 * SS)
    d.rounded_rectangle([x1 + 30 * SS, y1 + 30 * SS, x2 - 30 * SS, y2 - 30 * SS], radius=26 * SS,
                        outline=(255, 255, 255), width=8 * SS)
    # soft tufts pattern
    for r in range(4):
        for c in range(8):
            cx = x1 + 80 * SS + c * (x2 - x1 - 160 * SS) / 7
            cy = y1 + 80 * SS + r * (y2 - y1 - 160 * SS) / 3
            d.ellipse([cx - 9 * SS, cy - 9 * SS, cx + 9 * SS, cy + 9 * SS], fill=(120, 180, 225))
    # two wet footprints
    for fx, fy in [(0.40, 0.47), (0.56, 0.55)]:
        cx, cy = fx * W, fy * W
        d.ellipse([cx - 22 * SS, cy - 40 * SS, cx + 22 * SS, cy + 40 * SS], fill=(95, 150, 200))
        for k, (dx, dy) in enumerate([(-20, -56), (-6, -64), (8, -63), (20, -56), (28, -44)]):
            rr = (9 - k) * SS
            d.ellipse([cx + dx * SS - rr, cy + dy * SS - rr, cx + dx * SS + rr, cy + dy * SS + rr], fill=(95, 150, 200))
    return img


def birthday_card() -> Image.Image:
    img = Image.new("RGB", (W, W), "white")
    d = ImageDraw.Draw(img)
    # open card: left panel slightly angled, right panel front
    d.polygon([(0.12 * W, 0.22 * W), (0.50 * W, 0.18 * W), (0.50 * W, 0.86 * W), (0.12 * W, 0.80 * W)],
              fill=(255, 235, 240), outline=(200, 90, 120))
    d.rectangle([0.50 * W, 0.18 * W, 0.88 * W, 0.86 * W], fill=(255, 250, 235), outline=(200, 90, 120), width=5 * SS)
    d.line([0.50 * W, 0.18 * W, 0.50 * W, 0.86 * W], fill=(200, 90, 120), width=5 * SS)
    # cake on the right panel
    cx = 0.69 * W
    d.rectangle([cx - 90 * SS, 0.58 * W, cx + 90 * SS, 0.74 * W], fill=(240, 150, 180), outline=(170, 70, 110), width=4 * SS)
    d.rectangle([cx - 90 * SS, 0.58 * W, cx + 90 * SS, 0.62 * W], fill=(255, 255, 255))
    d.rectangle([cx - 60 * SS, 0.47 * W, cx + 60 * SS, 0.58 * W], fill=(250, 200, 120), outline=(170, 110, 50), width=4 * SS)
    for k in (-35, 0, 35):
        x = cx + k * SS
        d.rectangle([x - 6 * SS, 0.40 * W, x + 6 * SS, 0.47 * W], fill=(90, 160, 230))
        d.ellipse([x - 9 * SS, 0.36 * W, x + 9 * SS, 0.40 * W], fill=(255, 190, 40))
    # balloons on the left panel
    for bx, by, c in [(0.24, 0.36, (230, 70, 70)), (0.36, 0.30, (60, 150, 230)), (0.31, 0.46, (250, 200, 50))]:
        x, y = bx * W, by * W
        d.ellipse([x - 40 * SS, y - 52 * SS, x + 40 * SS, y + 52 * SS], fill=c)
        d.line([x, y + 52 * SS, x + 10 * SS, 0.72 * W], fill=(120, 120, 120), width=3 * SS)
    # confetti
    for x, y, c in [(0.58, 0.28, (230, 70, 70)), (0.80, 0.30, (60, 150, 230)), (0.62, 0.80, (80, 180, 90)),
                    (0.83, 0.79, (250, 200, 50)), (0.76, 0.40, (80, 180, 90))]:
        d.rectangle([x * W - 8 * SS, y * W - 8 * SS, x * W + 8 * SS, y * W + 8 * SS], fill=c)
    return img


DRAWINGS: dict[str, Callable[[], Image.Image]] = {
    "stop_sign": stop_sign,
    "street_sign": street_sign,
    "protractor": protractor,
    "party_hat": party_hat,
    "bath_mat": bath_mat,
    "birthday_card": birthday_card,
}


def main() -> None:
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = sys.argv[1]
    names = sys.argv[2:] or list(DRAWINGS)
    os.makedirs(out, exist_ok=True)
    for name in names:
        DRAWINGS[name]().resize((640, 640), Image.LANCZOS).save(os.path.join(out, f"{name}.png"))
        print("saved", name)


if __name__ == "__main__":
    main()
