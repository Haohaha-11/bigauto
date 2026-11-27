"""Trim near-white PNG margins and report DPI at the target print width."""

import argparse
import math
from pathlib import Path

from PIL import Image, ImageChops


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("src")
    parser.add_argument("dst")
    parser.add_argument("width_mm", type=float)
    parser.add_argument("--threshold", type=int, default=18, help="luminance diff from white (0-255, default 18)")
    parser.add_argument("--pad", type=int, default=24, help="pixel padding kept around content (default 24)")
    args = parser.parse_args()
    if not math.isfinite(args.width_mm) or args.width_mm <= 0:
        parser.error("width_mm must be finite and greater than zero")
    if args.threshold < 0 or args.threshold > 254:
        parser.error("--threshold must be between 0 and 254")
    if args.pad < 0:
        parser.error("--pad cannot be negative")

    try:
        with Image.open(args.src) as source:
            rgba = source.convert("RGBA")
    except (OSError, ValueError) as error:
        parser.exit(1, f"crop: cannot read image {args.src}: {error}\n")
    white = Image.new("RGBA", rgba.size, "white")
    image = Image.alpha_composite(white, rgba).convert("RGB")
    diff = ImageChops.difference(image, white.convert("RGB")).convert("L")
    bbox = diff.point(lambda value: 255 if value > args.threshold else 0).getbbox()
    if bbox is None:
        parser.exit(1, "crop: no visible content to crop\n")

    pad = args.pad
    left, top, right, bottom = bbox
    box = (
        max(0, left - pad), max(0, top - pad),
        min(image.width, right + pad), min(image.height, bottom + pad),
    )
    cropped = image.crop(box)
    dpi = cropped.width * 25.4 / args.width_mm
    dst = Path(args.dst)
    try:
        dst.parent.mkdir(parents=True, exist_ok=True)
        cropped.save(dst, dpi=(dpi, dpi))
    except OSError as error:
        parser.exit(1, f"crop: cannot write image {args.dst}: {error}\n")
    print(args.dst, cropped.size, f"{dpi:.0f} dpi at {args.width_mm} mm")


if __name__ == "__main__":
    main()
