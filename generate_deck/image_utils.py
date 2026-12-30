"""Shared image helpers for the deck scripts: fit an image into the 640 x 640 deck format and save WebP."""
from PIL import Image, ImageChops

SIZE = 640


def fit_on_white(img: Image.Image, pad: int = 40, threshold: int = 12) -> Image.Image:
    """Flatten on white, crop to the drawing, and centre it in a 640 x 640 square with padding."""
    rgba = img.convert("RGBA")
    bg = Image.new("RGBA", rgba.size, "white")
    bg.alpha_composite(rgba)
    rgb = bg.convert("RGB")
    diff = ImageChops.difference(rgb, Image.new("RGB", rgb.size, "white")).convert("L")
    box = diff.point(lambda p: 255 if p > threshold else 0).getbbox()
    if box:
        rgb = rgb.crop(box)
    r = (SIZE - 2 * pad) / max(rgb.size)
    rgb = rgb.resize((max(1, round(rgb.width * r)), max(1, round(rgb.height * r))), Image.LANCZOS)
    canvas = Image.new("RGB", (SIZE, SIZE), "white")
    canvas.paste(rgb, ((SIZE - rgb.width) // 2, (SIZE - rgb.height) // 2))
    return canvas


def save_webp(img: Image.Image, path: str) -> None:
    """Save as the app expects: 640 x 640 WebP, quality 85."""
    img.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS).save(path, "WEBP", quality=85, method=6)
