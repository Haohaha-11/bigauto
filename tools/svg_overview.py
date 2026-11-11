"""BigAuto v1: build vector overview/mechanism figures as SVG (+PDF via cairosvg) from a tiny spec.

Spec = dict with: width_mm, height_mm, panels=[{x,y,w,h,title,items:[...]}], arrows=[...], texts=[...]
All coordinates in mm. Text stays selectable. Font: Times New Roman (serif fallback).
"""
from __future__ import annotations
import math, json, sys
from pathlib import Path

FONT = "Times New Roman, Times, STIXGeneral, serif"
INK = "#243447"; ARROW = "#475569"; BLUE = "#0072B2"; VERM = "#D55E00"; GREEN = "#009E73"; ORANGE = "#E69F00"
FILL_BLUE = "#CFE5F5"; FILL_ORANGE = "#F8DCC5"; FILL_GREEN = "#CDEDE3"; GRAY = "#7F7F7F"; LIGHT = "#F2F2F2"

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")

class SVG:
    def __init__(self, w_mm, h_mm):
        self.w, self.h = w_mm, h_mm; self.parts = []
        self.parts.append('<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker>'
                          '<marker id="arrb" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="%s"/></marker></defs>' % (ARROW, BLUE))
    def rect(self, x, y, w, h, stroke=BLUE, fill="white", r=1.2, sw=0.3, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" ry="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{d}/>')
    MIN_PT = 7.0
    def text(self, x, y, s, size=8, weight="normal", anchor="start", color=INK, italic=False, family=FONT):
        size = max(size, self.MIN_PT)
        st = ' font-style="italic"' if italic else ""
        self.parts.append(f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size*0.352778:.3f}" font-weight="{weight}" text-anchor="{anchor}" fill="{color}"{st}>{esc(s)}</text>')
    def lines(self, x, y, rows, size=8, lh=None, anchor="start", color=INK, weight="normal"):
        size = max(size, self.MIN_PT); lh = lh or size * 0.3528 * 1.35
        for i, r in enumerate(rows): self.text(x, y + i * lh, r, size=size, anchor=anchor, color=color, weight=weight)
    def arrow(self, x1, y1, x2, y2, dash=None, color=ARROW, sw=0.35, label=None, lsize=7, loff=(0, -1.2), marker="arr"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}" marker-end="url(#{marker})"{d}/>')
        if label: self.text((x1 + x2) / 2 + loff[0], (y1 + y2) / 2 + loff[1], label, size=lsize, anchor="middle", color=color)
    def path(self, d, dash=None, color=ARROW, sw=0.35, fill="none", marker=True):
        ds = f' stroke-dasharray="{dash}"' if dash else ""; m = ' marker-end="url(#arr)"' if marker else ""
        self.parts.append(f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{sw}"{ds}{m}/>')
    def line(self, x1, y1, x2, y2, color=GRAY, sw=0.3, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{sw}"{d}/>')
    def circle(self, x, y, r, stroke=BLUE, fill="white", sw=0.3):
        self.parts.append(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
    def polyline(self, pts, color=BLUE, sw=0.5, fill="none", dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="{fill}" stroke="{color}" stroke-width="{sw}"{d}/>')
    def panel(self, x, y, w, h, title, stroke=BLUE, title_size=8.5):
        self.rect(x, y, w, h, stroke=stroke, fill="white", r=1.5, sw=0.35)
        self.text(x + 2.5, y + 4.2, title, size=title_size, weight="bold")
        self.line(x + 2.5, y + 5.6, x + w - 2.5, y + 5.6, color="#D9D9D9", sw=0.25)
    def box(self, x, y, w, h, label, stroke=VERM, fill="white", size=7.5, lines=None, weight="normal"):
        self.rect(x, y, w, h, stroke=stroke, fill=fill, r=1.0, sw=0.3)
        rows = lines or [label]; size = max(size, self.MIN_PT)
        lh = size * 0.3528 * 1.3; y0 = y + h / 2 - (len(rows) - 1) * lh / 2 + size * 0.3528 * 0.35
        for i, r in enumerate(rows): self.text(x + w / 2, y0 + i * lh, r, size=size, anchor="middle", weight=weight)
    def dump(self, path: Path, pdf=True):
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}mm" height="{self.h}mm" viewBox="0 0 {self.w} {self.h}">'
               f'<rect x="0" y="0" width="{self.w}" height="{self.h}" fill="white"/>' + "".join(self.parts) + "</svg>")
        path = Path(path); path.write_text(svg, encoding="utf-8")
        if pdf:
            from svglib.svglib import svg2rlg
            from reportlab.graphics import renderPDF
            d = svg2rlg(str(path)); renderPDF.drawToFile(d, str(path.with_suffix(".pdf")))
            try:
                import pymupdf
                pg = pymupdf.open(str(path.with_suffix(".pdf")))[0]
                pg.get_pixmap(dpi=200).save(str(path.with_suffix(".png")))
            except Exception as e:
                print("png preview skipped:", e)
        return path
