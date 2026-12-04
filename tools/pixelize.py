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


def to_lab(rgb):
    c = np.asarray(rgb, float) / 255
    c = np.where(c > 0.04045, ((c + 0.055) / 1.055) ** 2.4, c / 12.92)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = (c @ m.T) / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


PAL_LAB = to_lab(PAL)


def quant(rgb, lab=False):
    flat = rgb.reshape(-1, 1, 3).astype(float)
    if lab:
        # large-cell downscale path: Lab keeps hue/chroma, so colour-cast greens do not snap to palette greys
        d = (((to_lab(flat.reshape(-1, 3))[:, None, :] - PAL_LAB[None]) ** 2) * np.array([0.6, 1.5, 1.5])).sum(2)
    else:
        d = (((flat - PAL[None]) ** 2) * W8).sum(2)
        # hue term: Lab a/b distance stops saturated teal/cyan from snapping to palette greys
        # pixel chroma is boosted so dull slate-teal still compares closer to teal than to neutral grey
        # only cool pixels (a<-4: green/teal/cyan side) get it, warm skin/wood/leather stay untouched
        pab = to_lab(flat.reshape(-1, 3))[:, None, 1:]
        cool = (pab[..., 0] < -4) & (pab[..., 0] > -60)
        ab = np.where(cool[..., None], 3.5, 1.0) * pab - PAL_LAB[None, :, 1:]
        d = d + np.where(cool, 1.0, 0.0) * (ab ** 2).sum(2)
    return PAL[d.argmin(1)].reshape(rgb.shape).astype(np.uint8)


def is_key(rgb):
    r, g, b = (rgb[..., i].astype(int) for i in range(3))
    # strict: near-pure magenta only (violet/lavender art is never seed background)
    strict = (r > 190) & (b > 190) & (g < 90) & (abs(r - b) < 60)
    # loose: magenta + pinkish fringe; only kept when connected to strict magenta or the image border
    loose = ((r - g > 60) & (b - g > 45) & (g < 0.62 * np.minimum(r, b))) | strict
    cur = strict.copy()
    cur[0, :] |= loose[0, :]; cur[-1, :] |= loose[-1, :]
    cur[:, 0] |= loose[:, 0]; cur[:, -1] |= loose[:, -1]
    while True:
        d = cur.copy()
        d[1:] |= cur[:-1]; d[:-1] |= cur[1:]; d[:, 1:] |= cur[:, :-1]; d[:, :-1] |= cur[:, 1:]
        d &= loose
        if (d == cur).all(): return cur
        cur = d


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


def fit_phase(rgb, s):
    """Fixed cell size s (float): find the (ox, oy) phase that minimises within-cell colour variance."""
    f = rgb.astype(float)
    H, W = f.shape[:2]
    def cost(o, n):
        e = np.arange(0, int((n - o) // s) + 1) * s + o
        return np.round(e).astype(int)
    best = None
    for oy in range(int(s)):
        ey = cost(oy, H)
        for ox in range(int(s)):
            ex = cost(ox, W)
            sub = f[ey[0]:ey[-1], ex[0]:ex[-1]]
            ry, rx = ey[:-1] - ey[0], ex[:-1] - ex[0]
            n = np.diff(ey)[:, None] * np.diff(ex)[None, :]
            s1 = np.add.reduceat(np.add.reduceat(sub, ry, 0), rx, 1)
            s2 = np.add.reduceat(np.add.reduceat(sub ** 2, ry, 0), rx, 1)
            err = (s2 - s1 ** 2 / n[..., None]).sum() / n.sum()
            if best is None or err < best[0]: best = (err, float(ox), float(oy))
    return best[1], best[2]


def sample(rgb, s, ox, oy):
    H, W = rgb.shape[:2]
    n_y, n_x = int((H - oy) // s), int((W - ox) // s)
    out = np.zeros((n_y, n_x, 3), np.uint8)
    for i in range(n_y):
        for j in range(n_x):
            y0, x0 = oy + i * s, ox + j * s
            m = s / 8 if s > 9 else s / 4
            c = rgb[int(y0 + m):max(int(y0 + s - m), int(y0 + m) + 1),
                    int(x0 + m):max(int(x0 + s - m), int(x0 + m) + 1)].reshape(-1, 3)
            if s > 9:  # downscaling a finer raw grid: average, but keep outlines (mode would give speckle)
                dark = to_lab(c)[:, 0] < 22
                if dark.mean() >= 0.5:
                    c = c[dark]
                else:
                    keep = c[~dark] if (~dark).any() else c
                    out[i, j] = quant(keep.mean(0).reshape(1, 1, 3).astype(np.uint8), True)[0, 0]
                    continue
            q = quant(c.reshape(-1, 1, 3), s > 9).reshape(-1, 3)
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
        if grid[0] > 9: grid = (grid[0],) + fit_phase(rgb, grid[0])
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
    if s > 9: fr = {(208, 70, 60), (242, 160, 176)}  # large cells: violet is real art (robes), not fringe
    for _ in range(2):
        t = np.pad(a == 0, 1, constant_values=True)
        edge = t[:-2, 1:-1] | t[2:, 1:-1] | t[1:-1, :-2] | t[1:-1, 2:]
        bad = np.array([[tuple(c) in fr for c in row] for row in px]) & edge & (a > 0)
        a[bad] = 0
    px = px.copy(); px[a == 0] = 0  # keyed cells: no quantized-magenta (red) RGB left under alpha 0
    img = Image.fromarray(np.dstack([px, a]), "RGBA")
    return img.crop(img.getbbox()), round(s, 1)


def sheet(rgb, px=None):
    """Magenta-keyed sheet of mixed-size objects: one global grid, keyed cells transparent, no frame splitting."""
    key = is_key(rgb)
    if px: grid = (px, 0, 0)
    else:
        ys, xs = np.where(~key)
        cy, cx = int(np.median(ys)), int(np.median(xs))
        y0, x0 = max(0, cy - 200), max(0, cx - 200)
        s, ox, oy = fit_grid(rgb[y0:y0 + 400, x0:x0 + 400])
        grid = (s, (ox - x0) % s, (oy - y0) % s)
    s, ox, oy = grid
    px_ = sample(rgb, s, ox, oy)
    a = np.zeros(px_.shape[:2], np.uint8)
    for i in range(a.shape[0]):
        for j in range(a.shape[1]):
            cell = key[int(oy + i * s):int(oy + (i + 1) * s), int(ox + j * s):int(ox + (j + 1) * s)]
            a[i, j] = 0 if cell.mean() > 0.5 else 255
    fr = {(208, 70, 60), (242, 160, 176)}
    for _ in range(2):
        t = np.pad(a == 0, 1, constant_values=True)
        edge = t[:-2, 1:-1] | t[2:, 1:-1] | t[1:-1, :-2] | t[1:-1, 2:]
        bad = np.array([[tuple(c) in fr for c in row] for row in px_]) & edge & (a > 0)
        a[bad] = 0
    px_ = px_.copy(); px_[a == 0] = 0
    return Image.fromarray(np.dstack([px_, a]), "RGBA"), s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("raw"); ap.add_argument("out")
    ap.add_argument("--px", type=float); ap.add_argument("--no-key", action="store_true")
    ap.add_argument("--sheet", action="store_true", help="magenta-keyed mixed-size sheet, one global grid, no frame split")
    ap.add_argument("--cols", type=int, help="animation sheet: equal cells, columns per row")
    ap.add_argument("--rows", type=int, help="animation sheet: equal cells, number of rows")
    ap.add_argument("--frame", type=int, default=32)
    ap.add_argument("--height", type=int, help="target sprite height in art pixels (tallest sprite)")
    ap.add_argument("--blank", action="append", help="row,col cell to clear (repeatable), 0-indexed")
    a = ap.parse_args()
    rgb = np.asarray(Image.open(a.raw).convert("RGB"))

    if a.sheet:
        img, s = sheet(rgb, a.px); info = f"grid={s}"
    elif a.no_key:
        s = a.px or fit_grid(rgb[::1, ::1][:400, :400])[0]
        sx, ox, oy = (s, 0, 0) if a.px else fit_grid(rgb[:400, :400])
        img = Image.fromarray(sample(rgb, sx, ox, oy), "RGB"); info = f"grid={sx}"
    else:
        mask = ~is_key(rgb)
        rows, sprites = [], []
        if a.cols and a.rows:  # animation sheet: fixed equal cells keep row/frame order, FX stay in their frame
            H, W = mask.shape
            cells = []
            cnt, win = mask.sum(1), H // a.rows // 4
            yb = [0] + [k * H // a.rows - win + int(np.argmin(cnt[k * H // a.rows - win:k * H // a.rows + win]))
                        for k in range(1, a.rows)] + [H]
            for r in range(a.rows):
                for c in range(a.cols):
                    y0, y1, x0, x1 = yb[r], yb[r + 1], c * W // a.cols, (c + 1) * W // a.cols
                    m = mask[y0:y1, x0:x1]
                    ys, xs = np.where(m)
                    cells.append((y0, y1, x0, x1, (ys.max() - ys.min() + 1) if len(ys) else 0))
            tallest = max(cc[4] for cc in cells)
            for r in range(a.rows):
                row = []
                for c in range(a.cols):
                    y0, y1, x0, x1, bh = cells[r * a.cols + c]
                    hh = round(a.height * bh / tallest) if a.height else None
                    spr, s = sprite(rgb[y0:y1, x0:x1], a.px, hh); row.append(spr); sprites.append(s)
                rows.append(row)
        else:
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
        for rc in a.blank or []:  # garbage cells: "row,col" -> fully transparent
            br, bc = map(int, rc.split(","))
            img.paste((0, 0, 0, 0), (bc * F, br * F, (bc + 1) * F, (br + 1) * F))
        info = f"grids={sprites}"
    Path(a.out).parent.mkdir(parents=True, exist_ok=True)
    img.save(a.out)
    img.resize((img.width * 8, img.height * 8), Image.NEAREST).save(a.out.replace(".png", "_x8.png"))
    print(f"{info} -> {img.width}x{img.height} {a.out}")


if __name__ == "__main__":
    main()
