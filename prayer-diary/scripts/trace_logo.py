"""One-off: turn the supplied PFS logo artwork into vector outlines for the IDML and preview.

    pip install pillow numpy opencv-python-headless
    python scripts/trace_logo.py        -> assets/logos/pfs-logo-paths.json

It follows the edge of the 10,863 px artwork to within one pixel (about 0.004 mm at 48 mm wide)
and fits no curves, because curve fitting made the round letters visibly uneven.
Coordinates are fractions of the logo's width. Rerun only if the artwork changes.
"""
import json, os
import cv2, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
D = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "assets", "logos")
im = Image.open(os.path.join(D, "pfs-logo-primary.png")).convert("RGBA")
im = im.crop(im.getchannel("A").getbbox())
a = np.asarray(im)
cols = {"wordmark": (3, 84, 148), "scotland": (47, 141, 204), "reed": (253, 199, 55)}
near = np.stack([((a[..., :3].astype(int) - c) ** 2).sum(-1) for c in cols.values()]).argmin(0)
out = {"aspect": im.height / im.width, "parts": {}}
for i, n in enumerate(cols):
    m = ((near == i) & (a[..., 3] > 127)).astype("uint8")
    subs = []
    for c in cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_NONE)[0]:
        if cv2.contourArea(c) < 400: continue                 # stray specks
        c = cv2.approxPolyDP(c, 0.8, True)[:, 0, :]
        subs.append([[round((v + .5) / im.width, 6) for v in p] * 3 for p in c.tolist()])
    out["parts"][n] = subs
json.dump(out, open(os.path.join(D, "pfs-logo-paths.json"), "w"), separators=(",", ":"))
print({k: (len(v), sum(map(len, v))) for k, v in out["parts"].items()}, "(shapes, points)")
