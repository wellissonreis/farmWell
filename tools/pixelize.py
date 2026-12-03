#!/usr/bin/env python3
"""ASSETS worker: raw AI image -> true-resolution pixel art.

Sprites: pixelize.py RAW OUT --frame 32|48   (magenta bg; splits sheet, grid fitted per sprite)
Scenes/UI: pixelize.py RAW OUT --no-key [--px N]
Writes OUT (1x) and OUT_x8.png preview.
"""
import argparse, re
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def load_palette():
    sec = (ROOT / "art/STYLE.md").read_text().split("## Palette", 1)[1]
    return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)]
                     for h in re.findall(r"`#([0-9a-fA-F]{6})`", sec)], float)


PAL = load_palette()
W8 = np.array([0.30, 0.59, 0.11])


def quant(rgb):
    flat = rgb.reshape(-1, 1, 3).astype(float)
    idx = (((flat - PAL[None]) ** 2) * W8).sum(2).argmin(1)
    return PAL[idx].reshape(rgb.shape).astype(np.uint8)


def is_key(rgb):
    r, g, b = (rgb[..., i].astype(int) for i in range(3))
    return (r - g > 60) & (b - g > 45)  # magenta and pinkish fringe


def fit_grid(rgb, lo=4, hi=18):
    """Pick (s, ox, oy) minimising within-cell colour spread; prefer the largest s that is near-best."""
    f = rgb.astype(float)
    res = {}
    for s in range(lo, hi + 1):
        best = None
        for ox in range(s):
            for oy in range(s):
                c = f[oy:, ox:]
                h, w = c.shape[0] // s * s, c.shape[1] // s * s
                if h < s * 3 or w < s * 3: continue
                blk = c[:h, :w].reshape(h // s, s, w // s, s, 3)
                err = blk.std(axis=(1, 3)).mean()
                if best is None or err < best[0]: best = (err, ox, oy)
        if best: res[s] = best
    emin = min(v[0] for v in res.values())
    s = max(k for k, v in res.items() if v[0] <= emin * 1.25 + 2)
    return s, res[s][1], res[s][2]


def sample(rgb, s, ox, oy):
    H, W = rgb.shape[:2]
    n_y, n_x = int((H - oy) // s), int((W - ox) // s)
    out = np.zeros((n_y, n_x, 3), np.uint8)
    for i in range(n_y):
        for j in range(n_x):
            y0, x0 = oy + i * s, ox + j * s
            m = s / 4
            c = rgb[int(y0 + m):max(int(y0 + s - m), int(y0 + m) + 1),
                    int(x0 + m):max(int(x0 + s - m), int(x0 + m) + 1)].reshape(-1, 3)
            q = quant(c.reshape(-1, 1, 3)).reshape(-1, 3)
            vals, cnt = np.unique(q, axis=0, return_counts=True)  # mode of palette colours
            out[i, j] = vals[cnt.argmax()]
    return out


def bands(v):
    res, start = [], None
    for i, on in enumerate(list(v) + [False]):
        if on and start is None: start = i
        if not on and start is not None: res.append((start, i)); start = None
    return res


def sprite(rgb, s=None, height=None):
    if height:
        ys = np.where((~is_key(rgb)).any(1))[0]; xs = np.where((~is_key(rgb)).any(0))[0]
        rgb = rgb[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
        grid = (rgb.shape[0] / height, 0.0, 0.0)
    elif s: grid = (s, 0, 0)
    else: grid = fit_grid(rgb)
    raw_key = is_key(rgb)
    px = sample(rgb, *grid)
    s, ox, oy = grid
    a = np.zeros(px.shape[:2], np.uint8)
    for i in range(a.shape[0]):
        for j in range(a.shape[1]):
            cell = raw_key[int(oy + i * s):int(oy + (i + 1) * s), int(ox + j * s):int(ox + (j + 1) * s)]
            a[i, j] = 0 if cell.mean() > 0.5 else 255
    # drop magenta-fringe leftovers: red/pink/violet pixels touching transparency
    fr = {(208, 70, 60), (242, 160, 176), (163, 125, 224), (106, 75, 176)}
    for _ in range(2):
        t = np.pad(a == 0, 1, constant_values=True)
        edge = t[:-2, 1:-1] | t[2:, 1:-1] | t[1:-1, :-2] | t[1:-1, 2:]
        bad = np.array([[tuple(c) in fr for c in row] for row in px]) & edge & (a > 0)
        a[bad] = 0
    img = Image.fromarray(np.dstack([px, a]), "RGBA")
    return img.crop(img.getbbox()), round(s, 1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out")
    ap.add_argument("--px", type=int); ap.add_argument("--no-key", action="store_true")
    ap.add_argument("--frame", type=int, default=32)
    ap.add_argument("--height", type=int, help="target sprite height in art pixels (tallest sprite)")
    a = ap.parse_args()
    rgb = np.asarray(Image.open(a.raw).convert("RGB"))

    if a.no_key:
        s = a.px or fit_grid(rgb[::1, ::1][:400, :400])[0]
        sx, ox, oy = (s, 0, 0) if a.px else fit_grid(rgb[:400, :400])
        img = Image.fromarray(sample(rgb, sx, ox, oy), "RGB"); info = f"grid={sx}"
    else:
        mask = ~is_key(rgb)
        rows, sprites = [], []
        tallest = max(y1 - y0 for y0, y1 in bands(mask.any(1)))
        for y0, y1 in bands(mask.any(1)):
            if y1 - y0 < 30: continue
            row = []
            for x0, x1 in bands(mask[y0:y1].any(0)):
                if x1 - x0 < 30: continue
                pad = 4
                crop = rgb[max(0, y0 - pad):y1 + pad, max(0, x0 - pad):x1 + pad]
                hh = round(a.height * (y1 - y0) / tallest) if a.height else None
                spr, s = sprite(crop, a.px, hh); row.append(spr); sprites.append(s)
            rows.append(row)
        F = a.frame
        img = Image.new("RGBA", (max(map(len, rows)) * F, len(rows) * F), (0, 0, 0, 0))
        for r, row in enumerate(rows):
            for c, spr in enumerate(row):
                if spr.width > F or spr.height > F: print(f"warn r{r}c{c} {spr.size} > {F}")
                img.paste(spr, (c * F + (F - spr.width) // 2, r * F + F - spr.height - 1))
        info = f"grids={sprites}"
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    img.save(a.out)
    img.resize((img.width * 8, img.height * 8), Image.NEAREST).save(a.out.replace(".png", "_x8.png"))
    print(f"{info} -> {img.width}x{img.height} {a.out}")


if __name__ == "__main__":
    main()
