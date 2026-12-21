"""
Convert deck images (PNG/JPG) to WebP and update the require() paths in imagesMap.ts.

Usage: python convert_images_webp.py <deck_folder> [<deck_folder> ...]
The script can be run again: images already in WebP are skipped.
"""

import os
import re
import sys
from PIL import Image

SOURCE_EXTENSIONS = (".png", ".jpg", ".jpeg")
WEBP_QUALITY = 85


def convert_image(source_path: str) -> str:
    """
    Save an image as WebP next to the original and delete the original.

    Args:
        source_path: Path of the PNG/JPG image

    Returns:
        Path of the WebP image
    """
    target_path = os.path.splitext(source_path)[0] + ".webp"
    with Image.open(source_path) as img:
        has_alpha = img.mode in ("RGBA", "LA") or (img.mode == "P" and "transparency" in img.info)
        img = img.convert("RGBA" if has_alpha else "RGB")
        img.save(target_path, "WEBP", quality=WEBP_QUALITY, method=6)
    os.remove(source_path)
    return target_path


def update_images_map(map_path: str) -> int:
    """
    Point every require() of imagesMap.ts to the .webp file.

    Args:
        map_path: Path of imagesMap.ts

    Returns:
        Number of paths changed
    """
    with open(map_path, encoding="utf-8") as f:
        content = f.read()
    pattern = r"(require\(\s*['\"]\./images/[^'\"]+)\.(?:png|jpe?g)(['\"])"
    new_content, count = re.subn(pattern, r"\1.webp\2", content, flags=re.IGNORECASE)
    with open(map_path, "w", encoding="utf-8") as f:
        f.write(new_content)
    return count


def convert_deck(deck_folder: str) -> None:
    """
    Convert all the images of a deck and update its imagesMap.ts.

    Args:
        deck_folder: Deck folder containing images/ and imagesMap.ts
    """
    images_folder = os.path.join(deck_folder, "images")
    before = after = converted = 0
    for name in sorted(os.listdir(images_folder)):
        path = os.path.join(images_folder, name)
        if not name.lower().endswith(SOURCE_EXTENSIONS):
            continue
        before += os.path.getsize(path)
        after += os.path.getsize(convert_image(path))
        converted += 1
    changed = update_images_map(os.path.join(deck_folder, "imagesMap.ts"))
    print(
        f"{os.path.basename(os.path.normpath(deck_folder))}: {converted} images converted, "
        f"{before / 2**20:.1f} MB -> {after / 2**20:.1f} MB, {changed} paths updated in imagesMap.ts"
    )


def main() -> None:
    """Convert the decks given on the command line."""
    if len(sys.argv) < 2:
        print("Usage: python convert_images_webp.py <deck_folder> [<deck_folder> ...]")
        sys.exit(1)
    for deck_folder in sys.argv[1:]:
        convert_deck(deck_folder)


if __name__ == "__main__":
    main()
