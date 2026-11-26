"""Measure embedded figure widths and visible text in a compiled manuscript PDF."""

import argparse
import json
import math
from pathlib import Path

import pymupdf
from PIL import Image

PT_TO_MM = 25.4 / 72


def sizeable(rect, page, *, embedded=False):
    if rect.width <= 60 or rect.height <= 24:
        return False
    # Explicit embedded images/forms remain measurable even when near-full-page.
    # The upper bound is only a heuristic for unstructured drawing clusters.
    return embedded or (rect.width < page.rect.width * 0.95
                        and rect.height < page.rect.height * 0.95)


def vector_form_boxes(page):
    xobjects = page.get_xobjects()
    if not xobjects:
        return []
    boxes = []
    # Ordinary Form XObjects need not have a transparency group. Their top-level
    # bounds are in PDF coordinates; convert before text extraction and QA.
    for _, _, invoker, bounds in xobjects:
        if invoker == 0:
            rect = pymupdf.Rect(bounds) * page.transformation_matrix
            if sizeable(rect, page, embedded=True) and not any(rect in outer for outer in boxes):
                boxes.append(rect)
    drawings = page.get_drawings(extended=True)
    for group, clip in zip(drawings, drawings[1:]):
        if group["type"] != "group" or clip["type"] != "clip":
            continue
        if clip["level"] != group["level"] + 1:
            continue
        rect = pymupdf.Rect(group["rect"])
        # A figure imported as a Form XObject has a group and clipping path
        # at the embedded size. Internal drawing clips omit the outer padding.
        if rect != clip["scissor"] or not sizeable(rect, page, embedded=True):
            continue
        if any(rect in outer for outer in boxes):
            continue
        boxes.append(rect)
    return boxes


def page_figure_boxes(page):
    forms = vector_form_boxes(page)
    boxes = [("vector", "form", rect) for rect in forms]
    for image in page.get_image_info():
        rect = pymupdf.Rect(image["bbox"])
        if sizeable(rect, page, embedded=True) and not any(rect in form for form in forms):
            boxes.append(("image", "image", rect))
    if not boxes:
        # Direct page drawings have no embedded canvas from which to measure
        # the exact figure width. Keep clusters as visual QA hints.
        drawings = page.get_drawings()
        if len(drawings) >= 30:
            for rect in page.cluster_drawings(drawings=drawings):
                if sizeable(rect, page):
                    boxes.append(("vector", "drawing cluster", rect))
    return boxes


def min_font_in(page, rect):
    sizes = [
        round(span["size"], 2)
        for block in page.get_text("dict", clip=rect)["blocks"]
        for line in block.get("lines", [])
        for span in line.get("spans", [])
        if span["text"].strip()
    ]
    return (min(sizes) if sizes else None, len(sizes))


def write_contact_sheets(thumbs, out):
    for start in range(0, len(thumbs), 6):
        batch = thumbs[start:start + 6]
        width = max(image.width for image in batch)
        height = max(image.height for image in batch)
        sheet = Image.new("RGB", (width * 3, height * 2), "white")
        for index, image in enumerate(batch):
            sheet.paste(image, ((index % 3) * width, (index // 3) * height))
        sheet.save(out / f"pages_{start + 1:02d}-{start + len(batch):02d}.png")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--min-pt", type=float, default=8)
    parser.add_argument("--width-mm", type=float, help="expected embedded width for all figures")
    parser.add_argument("--expect-figures", type=int)
    parser.add_argument("--margin-pt", type=float, default=20,
                        help="minimum distance from the page edge; outside-page clipping always fails")
    parser.add_argument("--check", action="store_true", help="exit 1 for failures, 2 for typography needing manual review, otherwise 0")
    args = parser.parse_args()
    for option, value in (("--min-pt", args.min_pt), ("--width-mm", args.width_mm)):
        if value is not None and (not math.isfinite(value) or value <= 0):
            parser.error(f"{option} must be finite and greater than zero")
    if not math.isfinite(args.margin_pt) or args.margin_pt < 0:
        parser.error("--margin-pt must be finite and nonnegative")
    if args.expect_figures is not None and args.expect_figures < 0:
        parser.error("--expect-figures cannot be negative")

    out = (args.out or args.pdf.with_suffix("")).resolve()
    out.mkdir(parents=True, exist_ok=True)
    thumbs = []
    with pymupdf.open(args.pdf) as document:
        report = {
            "pdf": str(args.pdf), "pages": len(document),
            "page_size_mm": [round(value * PT_TO_MM, 1) for value in (document[0].rect.width, document[0].rect.height)],
            "margin_pt": args.margin_pt,
            "figures": [], "fails": [], "notes": [], "needs_review": [],
        }
        for number, page in enumerate(document, start=1):
            pixmap = page.get_pixmap(dpi=60)
            thumbs.append(Image.frombytes("RGB", (pixmap.width, pixmap.height), pixmap.samples))
            raster_boxes = [pymupdf.Rect(item["bbox"]) for item in page.get_image_info()]
            for kind, source, rect in page_figure_boxes(page):
                minimum, spans = min_font_in(page, rect)
                width_mm = rect.width * PT_TO_MM
                # Extractable labels do not certify text inside a bitmap in the same figure.
                has_raster = any(rect.intersects(box) for box in raster_boxes)
                report["figures"].append({
                    "page": number, "kind": kind, "source": source,
                    "width_mm": round(width_mm, 1), "height_mm": round(rect.height * PT_TO_MM, 1),
                    "min_font_pt": minimum, "n_text_spans": spans,
                    "has_raster": has_raster,
                })
                location = f"p{number} {kind}"
                if minimum is None or has_raster:
                    reason = "contains raster content" if has_raster else "no extractable text"
                    message = f"{location}: {reason}; typography requires manual review"
                    report["notes"].append(message)
                    report["needs_review"].append(message)
                if minimum is not None and minimum < args.min_pt:
                    report["fails"].append(f"{location}: min font {minimum:g}pt < {args.min_pt:g}pt")
                if not page.rect.contains(rect):
                    report["fails"].append(f"{location}: figure extends outside page bounds (clipping)")
                elif (rect.x0 < page.rect.x0 + args.margin_pt or rect.x1 > page.rect.x1 - args.margin_pt
                        or rect.y0 < page.rect.y0 + args.margin_pt or rect.y1 > page.rect.y1 - args.margin_pt):
                    report["fails"].append(f"{location}: figure is within {args.margin_pt:g}pt of page edge")
                if args.width_mm is not None:
                    if source == "drawing cluster":
                        report["fails"].append(f"{location}: cannot measure exact width of a drawing cluster")
                    elif abs(width_mm - args.width_mm) > 0.5:
                        report["fails"].append(f"{location}: width {width_mm:.1f}mm differs from {args.width_mm:g}mm")
    if args.expect_figures is not None and len(report["figures"]) != args.expect_figures:
        report["fails"].append(f"found {len(report['figures'])} figures, expected {args.expect_figures}")

    report["status"] = "failed" if report["fails"] else ("needs_review" if report["needs_review"] else "passed")
    write_contact_sheets(thumbs, out)
    result = json.dumps(report, indent=2, ensure_ascii=False)
    (out / "qa.json").write_text(result + "\n", encoding="utf-8")
    print(result)
    return (1 if report["fails"] else 2 if report["needs_review"] else 0) if args.check else 0


if __name__ == "__main__":
    raise SystemExit(main())
