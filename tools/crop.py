"""Trim near-white margins from a generated PNG, keep a small border, report size/dpi at target width."""
import sys; from PIL import Image, ImageChops
src, dst, width_mm = sys.argv[1], sys.argv[2], float(sys.argv[3])
im = Image.open(src).convert("RGB"); bg = Image.new("RGB", im.size, (255,255,255))
diff = ImageChops.difference(im, bg).convert("L").point(lambda v: 255 if v > 18 else 0)
bbox = diff.getbbox(); pad = 24
box = (max(0,bbox[0]-pad), max(0,bbox[1]-pad), min(im.width,bbox[2]+pad), min(im.height,bbox[3]+pad))
out = im.crop(box); dpi = out.width / (width_mm/25.4); out.save(dst, dpi=(int(dpi), int(dpi)))
print(dst, out.size, f"{dpi:.0f} dpi at {width_mm} mm")
