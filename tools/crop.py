"""Trim near-white PNG margins and report DPI at the target print width."""

import argparse
import math

from PIL import Image, ImageChops


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src")
    parser.add_argument("dst")
    parser.add_argument("width_mm", type=float)
    args = parser.parse_args()
    if not math.isfinite(args.width_mm) or args.width_mm <= 0:
        parser.error("width_mm must be finite and greater than zero")

    with Image.open(args.src) as source:
        rgba = source.convert("RGBA")
    white = Image.new("RGBA", rgba.size, "white")
    image = Image.alpha_composite(white, rgba).convert("RGB")
    diff = ImageChops.difference(image, white.convert("RGB")).convert("L")
    bbox = diff.point(lambda value: 255 if value > 18 else 0).getbbox()
    if bbox is None:
        parser.exit(1, "crop: no visible content to crop\n")

    pad = 24
    left, top, right, bottom = bbox
    box = (
        max(0, left - pad), max(0, top - pad),
        min(image.width, right + pad), min(image.height, bottom + pad),
    )
    cropped = image.crop(box)
    dpi = cropped.width * 25.4 / args.width_mm
    cropped.save(args.dst, dpi=(dpi, dpi))
    print(args.dst, cropped.size, f"{dpi:.0f} dpi at {args.width_mm} mm")


if __name__ == "__main__":
    main()
