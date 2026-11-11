"""BigAuto v1 figure QA for a compiled PDF.

Usage: python fig_qa.py paper.pdf [--out qa_dir]
Outputs: contact sheets (6 pages each), per-page min font size of text inside figure regions,
         figure bounding-box widths in mm, and a qa.json summary.
Figure regions are detected as page areas with dense vector drawings or embedded images.
"""
import sys, json, argparse
from pathlib import Path
import pymupdf
from PIL import Image

def page_figure_boxes(page):
    boxes = []
    for img in page.get_image_info():
        r = pymupdf.Rect(img["bbox"])
        if r.width > 60 and r.height > 40:
            boxes.append(("image", r))
    # vector drawings: union of many small paths -> cluster by proximity
    rects = [pymupdf.Rect(d["rect"]) for d in page.get_drawings() if d.get("rect")]
    rects = [r for r in rects if r.width < page.rect.width * 0.95]
    if len(rects) >= 30:
        u = pymupdf.Rect(rects[0])
        for r in rects[1:]:
            u |= r
        if u.width > 60 and u.height > 40:
            boxes.append(("vector", u))
    return boxes

def min_font_in(page, rect):
    sizes = []
    for b in page.get_text("dict", clip=rect)["blocks"]:
        for l in b.get("lines", []):
            for s in l.get("spans", []):
                if s["text"].strip():
                    sizes.append(round(s["size"], 2))
    return (min(sizes) if sizes else None, len(sizes))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf"); ap.add_argument("--out", default=None); ap.add_argument("--min-pt", type=float, default=7.0)
    a = ap.parse_args()
    pdf = Path(a.pdf); out = Path(a.out or pdf.with_suffix("")).resolve(); out.mkdir(parents=True, exist_ok=True)
    doc = pymupdf.open(pdf)
    report = {"pdf": str(pdf), "pages": len(doc), "page_size_mm": [round(doc[0].rect.width/72*25.4,1), round(doc[0].rect.height/72*25.4,1)], "figures": [], "fails": []}
    thumbs = []
    for i, page in enumerate(doc):
        pix = page.get_pixmap(dpi=60); thumbs.append(Image.frombytes("RGB", [pix.width, pix.height], pix.samples))
        for kind, r in page_figure_boxes(page):
            mn, n = min_font_in(page, r)
            entry = {"page": i+1, "kind": kind, "width_mm": round(r.width/72*25.4,1), "height_mm": round(r.height/72*25.4,1), "min_font_pt": mn, "n_text_spans": n}
            report["figures"].append(entry)
            if mn is not None and mn < a.min_pt:
                report["fails"].append(f"p{i+1} {kind}: min font {mn}pt < {a.min_pt}pt")
            if r.x0 < page.rect.x0 + 20 or r.x1 > page.rect.x1 - 20:
                report["fails"].append(f"p{i+1} {kind}: figure touches page margin (possible clipping)")
    w, h = thumbs[0].size
    for s in range(0, len(thumbs), 6):
        sheet = Image.new("RGB", (w*3, h*2), "white")
        for j, im in enumerate(thumbs[s:s+6]):
            sheet.paste(im, ((j%3)*w, (j//3)*h))
        sheet.save(out / f"pages_{s+1:02d}-{min(s+6,len(thumbs)):02d}.png")
    (out / "qa.json").write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(json.dumps(report, indent=1, ensure_ascii=False))

if __name__ == "__main__":
    main()
