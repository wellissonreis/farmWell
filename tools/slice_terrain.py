#!/usr/bin/env python3
"""Slice a magenta-gutter tile grid into an exact 16px tilesheet (processing only).
Usage: slice_terrain.py RAW OUT_SHEET --cols 8 --rows 11"""
import sys
import numpy as np
from PIL import Image
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from pixelize import load_palette

def runs(mask):
    out, s = [], None
    for i, m in enumerate(list(mask) + [False]):
        if m and s is None: s = i
        if not m and s is not None: out.append((s, i)); s = None
    return out

raw, out = sys.argv[1], sys.argv[2]
cols = int(sys.argv[sys.argv.index("--cols") + 1]); rows = int(sys.argv[sys.argv.index("--rows") + 1])
im = Image.open(raw).convert("RGB"); a = np.asarray(im).astype(int)
mag = (a[..., 0] > 200) & (a[..., 1] < 80) & (a[..., 2] > 200)
xs = runs(mag.mean(0) < 0.5); ys = runs(mag.mean(1) < 0.5)
xs = [r for r in xs if r[1] - r[0] > 40]; ys = [r for r in ys if r[1] - r[0] > 40]
assert len(xs) == cols and len(ys) == rows, (len(xs), len(ys))
pal = np.array(load_palette(), int)
sheet = Image.new("RGBA", (cols * 16, rows * 16))
for r, (y0, y1) in enumerate(ys):
    for c, (x0, x1) in enumerate(xs):
        cell = im.crop((x0 + 2, y0 + 2, x1 - 2, y1 - 2)).resize((16, 16), Image.BOX)
        p = np.asarray(cell).astype(int).reshape(-1, 3)
        idx = ((p[:, None, :] - pal[None]) ** 2).sum(2).argmin(1)
        q = pal[idx].reshape(16, 16, 3).astype(np.uint8)
        sheet.paste(Image.fromarray(q, "RGB"), (c * 16, r * 16))
sheet.save(out)
sheet.resize((sheet.width * 8, sheet.height * 8), Image.NEAREST).save(out.replace(".png", "_x8.png"))
print(sheet.size)
