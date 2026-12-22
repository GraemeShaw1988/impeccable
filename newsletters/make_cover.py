"""Make a web cover from a newsletter PDF, cut to the trim edge (no bleed or crop marks).
Usage: python make_cover.py newsletter.pdf covers/summer-2027.webp [width] [quality]   (needs pymupdf, pillow)"""
import sys, pymupdf
from PIL import Image
pdf, out, w = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 320
p = pymupdf.open(pdf)[0]; t = p.trimbox
pix = p.get_pixmap(clip=t, matrix=pymupdf.Matrix(3, 3))
im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples) if pix.n == 3 else None
im.resize((w, round(w * im.height / im.width)), Image.LANCZOS).save(out, quality=int(sys.argv[4]) if len(sys.argv) > 4 else 58, method=6)
