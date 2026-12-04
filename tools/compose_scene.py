#!/usr/bin/env python3
"""Compose true-scale in-game mockups from real shipped sprites (processing only).

Canvas = game camera 480x270 on a 16px grid; sprites pasted at native size;
output = c_final.png (native) + b_final_ampliado.png (x4 nearest = 1920x1080).
Only simple rectangles (bars, fog, tint) are drawn; no new art.
"""
import glob
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
W, H, T = 480, 270, 16
_cache = {}


def sheet(n):
    if n not in _cache:
        f = glob.glob(str(ROOT / f"art/review/{n}_*/c_final.png"))[0]
        _cache[n] = Image.open(f).convert("RGBA")
    return _cache[n]


def grab(n, x0, y0, x1, y1, trim=True):
    im = sheet(n).crop((x0, y0, x1, y1))
    if trim:
        bb = im.getbbox()
        if bb:
            im = im.crop(bb)
    return im


def tile(tx, ty):
    return grab(82, tx * T, ty * T, tx * T + T, ty * T + T, trim=False)


def terr(c, r):
    """Tile from the new terrain autotile sheet (108), 8 cols x 11 rows."""
    return grab(108, c * T, r * T, c * T + T, r * T + T, trim=False)


def prop(x0, y0, x1, y1):
    return grab(109, x0, y0, x1, y1)


TREES = {"oak": (13, 18, 54, 62), "pine": (64, 18, 98, 62), "apple": (108, 20, 146, 61),
         "birch": (156, 18, 191, 62), "dead": (201, 22, 234, 62), "big": (244, 5, 312, 63)}
BUSHES = [(10, 84, 26, 97), (37, 81, 57, 97), (67, 80, 88, 97)]
ROCKS = [(102, 88, 112, 96), (124, 83, 141, 96), (150, 79, 172, 97)]
STUMP, LOG, TUFT, CATTAIL = (184, 82, 207, 97), (220, 82, 243, 96), (255, 80, 277, 97), (291, 76, 310, 97)
SHADOW = (256, 117, 289, 124)
GLOW = {"torch": (47, 143, 70, 168), "lantern": (118, 142, 150, 171), "window": (177, 142, 229, 170),
        "rune": (274, 141, 314, 169)}
FIREFLY = [(14, 190, 22, 198), (34, 189, 43, 198), (52, 187, 67, 198)]


def shadow(cv, x, y, w):
    """Soft ground shadow (real sprite, scaled) centred on the feet at (x, y)."""
    sh = prop(*SHADOW)
    h = max(3, round(w * 0.24))
    sh = sh.resize((int(w), h), Image.NEAREST)
    a = sh.getchannel("A").point(lambda v: int(v * 0.5))
    sh.putalpha(a)
    cv.alpha_composite(sh, (int(x - w // 2), int(y - h // 2 - 1)))


def patch(cv, row0, tx0, ty0, w, h):
    """3x3 autotile block (cols 0-2, rows row0..row0+2) stretched to w x h tiles; middle rows/cols repeat."""
    for j in range(h):
        r = row0 + (0 if j == 0 else 2 if j == h - 1 else 1)
        for i in range(w):
            c = 0 if i == 0 else 2 if i == w - 1 else 1
            cv.alpha_composite(terr(c, r), ((tx0 + i) * T, (ty0 + j) * T))


def put(cv, im, x, y, sh=None):
    """Paste with bottom-center anchor at (x, y); sh = shadow width (default 0.8 x sprite width, 0 = none)."""
    w = im.width * 0.8 if sh is None else sh
    if w:
        shadow(cv, x, y, w)
    cv.alpha_composite(im, (int(x - im.width // 2), int(y - im.height)))


def hero(row, col):
    return grab(75, col * 48, row * 48, col * 48 + 48, row * 48 + 48)


CROP_CX = [20, 42, 62, 85, 107, 130, 150]
CROP_CY = [12, 30, 47, 64, 81, 96, 109, 122, 135, 147]


def crop_cell(row, col):
    # crops sheet (101): 7 cols, centres measured on the sheet; window bounded by neighbouring rows
    cx, cy = CROP_CX[col], CROP_CY[row]
    y0 = (CROP_CY[row - 1] + cy) // 2 if row else cy - 9
    y1 = (cy + CROP_CY[row + 1]) // 2 + 1 if row < 9 else cy + 9
    return grab(101, cx - 11, y0, cx + 11, y1)


def fence_tile(c, r):
    """Tile from the fence set (110): 11 cols x 2 rows (row 0 wood, row 1 stone)."""
    return grab(110, c * T, r * T, c * T + T, r * T + T, trim=False)


POND = ["..XXXX.", ".XXXXXX", "XXXXXXX", "XXXXXX.", ".XXXX.."]


def draw_pond(cv, tx0, ty0, rnd):
    """Organic pond: shoreline edge tiles chosen from the water mask (108 water block, cols 0-2 rows 7-9)."""
    m = [[ch == "X" for ch in row] for row in POND]
    H_, W_ = len(m), len(m[0])

    def w(i, j):
        return 0 <= j < H_ and 0 <= i < W_ and m[j][i]

    for j in range(H_):
        for i in range(W_):
            if not m[j][i]:
                continue
            n, so, we, e = w(i, j - 1), w(i, j + 1), w(i - 1, j), w(i + 1, j)
            r = 7 if not n else 9 if not so else 8
            c = 0 if not we else 2 if not e else 1
            if (r, c) == (8, 1) and rnd.random() < 0.25:
                t = terr(rnd.choice([5, 6, 7]), 9)
            else:
                t = terr(c, r)
            cv.alpha_composite(t, ((tx0 + i) * T, (ty0 + j) * T))


FIELD = (9, 3, 13, 5)            # tilled block: tx, ty, w, h (tiles)


def crops(cv, rnd):
    """Crop stage sprites (101) on the tilled tiles, one crop type per row, mixed stages."""
    tx0, ty0, w_, h_ = FIELD
    for j, kind in zip(range(ty0 + 1, ty0 + h_ - 1), [1, 0, 4]):
        for i in range(tx0 + 1, tx0 + w_ - 1):
            stage = rnd.choices([1, 2, 3, 4], [2, 3, 3, 2])[0]
            put(cv, crop_cell(kind, stage), i * T + 8, j * T + 14, 0)


def fence(cv, gate=True):
    """Wooden fence (110) ringing the tilled field, closed gate on the bottom side."""
    tx0, ty0, w_, h_ = FIELD
    x0, x1, y0, y1 = tx0 - 1, tx0 + w_, ty0 - 1, ty0 + h_
    for i in range(x0, x1 + 1):
        top = 4 if i == x0 else 5 if i == x1 else 0
        bot = 6 if i == x0 else 7 if i == x1 else (9 if gate and i == (x0 + x1) // 2 else 0)
        cv.alpha_composite(fence_tile(top, 0), (i * T, y0 * T))
        cv.alpha_composite(fence_tile(bot, 0), (i * T, y1 * T))
    for j in range(y0 + 1, y1):
        for i in (x0, x1):
            cv.alpha_composite(fence_tile(3, 0), (i * T, j * T))


def icon(r, c):
    return grab(99, c * 51, r * 51, c * 51 + 51, r * 51 + 51)


def base_farm(seed=3, pond=False, wood_fence=True):
    pond_ = pond
    rnd = random.Random(seed)
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    # seeded grass variants: mostly plain/patch, rare decor tiles (all seam-free)
    for ty in range(0, 17):
        for tx in range(30):
            c = rnd.choices(range(8), [44, 1, 2, 2, 2, 3, 1, 1])[0]
            cv.alpha_composite(terr(c, 0), (tx * T, ty * T))
    # dirt path along the bottom (3 rows, edge tiles blend into grass); runs off-canvas both sides
    patch(cv, 1, -1, 12, 32, 3)
    # tilled field: 3x3 autotile block with seedlings
    patch(cv, 4, *FIELD)
    if pond_:
        draw_pond(cv, 0, 1, rnd)
    # rocks, bushes, tufts (shadowed props)
    for x, y, k in [(250, 186, 0), (36, 168, 1), (440, 180, 2), (300, 100, 1), (112, 178, 0), (410, 120, 1)]:
        put(cv, prop(*BUSHES[k % 3]), x, y)
    for x, y, k in [(60, 150, 1), (320, 190, 0), (410, 168, 2)]:
        put(cv, prop(*ROCKS[k]), x, y)
    put(cv, prop(*STUMP), 104, 120)
    crops(cv, rnd)
    if wood_fence:
        fence(cv)
    for x, y in [(240, 44), (60, 195), (435, 100)]:
        put(cv, prop(*TUFT), x, y, 0)
    if pond:
        for x, y in [(26, 100), (84, 100), (114, 58), (48, 24)]:
            put(cv, prop(*CATTAIL), x, y, 0)
    # trees framing the edges (shadow under each)
    for k, x, y in [("big", 30, 40), ("oak", 454, 66), ("pine", 424, 30), ("apple", 205, 188),
                    ("birch", 330, 52), ("pine", 18, 202), ("oak", 466, 200), ("big", 440, 262)]:
        put(cv, prop(*TREES[k]), x, y, prop(*TREES[k]).width * 0.9)
    return cv


def objects_farm(cv):
    # barrel, sprinkler (84), chickens (85), cow
    put(cv, grab(84, 10, 10, 36, 40), 70, 120)
    put(cv, grab(84, 4, 130, 36, 164), 236, 112)
    put(cv, grab(85, 12, 2, 34, 22), 330, 150)
    put(cv, grab(85, 46, 2, 68, 22), 362, 162)
    put(cv, grab(85, 12, 26, 34, 38), 346, 172)
    put(cv, grab(85, 0, 86, 36, 106), 120, 200)
    # player with hoe, right-facing, on the field edge
    put(cv, hero(4, 0), 190, 150)


def hotbar(cv):
    bar = grab(31, 34, 69, 271, 101)
    put(cv, bar, W // 2, H - 4)


def save(name, cv):
    out = ROOT / "art/review" / name
    for f in out.glob("*"):
        f.unlink()
    cv = cv.convert("RGB")
    cv.save(out / "c_final.png")
    cv.resize((W * 4, H * 4), Image.NEAREST).save(out / "b_final_ampliado.png")


def bar(cv, x, y, w, h, frac, col):
    d = ImageDraw.Draw(cv)
    d.rectangle([x - 1, y - 1, x + w, y + h], fill=(30, 20, 28, 255))
    d.rectangle([x, y, x + int(w * frac) - 1, y + h - 1], fill=col)


def fog(cv, centre, radius):
    mask = Image.new("L", (W, H), 235)
    d = ImageDraw.Draw(mask)
    for r, a in [(radius + 24, 190), (radius + 12, 120), (radius + 4, 60), (radius, 0)]:
        d.ellipse([centre[0] - r, centre[1] - r, centre[0] + r, centre[1] + r], fill=a)
    dark = Image.new("RGBA", (W, H), (8, 10, 22, 255))
    cv.paste(dark, (0, 0), mask)


def scene_93():
    cv = base_farm(pond=True)
    objects_farm(cv)
    hotbar(cv)
    save("93_visao_em_jogo", cv)


def scene_97():
    cv = base_farm(seed=5)
    put(cv, hero(9, 0), 150, 160)
    put(cv, grab(106, 14, 7, 41, 30), 300, 150)          # hedgehog raider
    put(cv, grab(106, 14, 71, 42, 91), 340, 190)         # mouse raider
    put(cv, grab(98, 192, 64, 256, 128), 225, 150)       # fire bolt
    put(cv, grab(98, 256, 64, 320, 128), 300, 150)       # impact
    # HP / mana bars (rectangles) + Q W E R spell icons
    bar(cv, 8, 8, 70, 6, 0.75, (200, 60, 60, 255))
    bar(cv, 8, 18, 70, 6, 0.55, (60, 120, 220, 255))
    for i, (r, c) in enumerate([(0, 3), (1, 0), (1, 3), (1, 2)]):
        ic = icon(r, c)
        x = W // 2 - 2 * 52 + i * 52 + 26
        put(cv, ic, x, H - 6)
    cv.alpha_composite(Image.new("RGBA", (1, 1)), (0, 0))
    save("97_ui_combate_controles", cv)


def scene_100():
    cv = base_farm(pond=True)
    objects_farm(cv)
    mini = cv.resize((W // 8, H // 8), Image.NEAREST)
    fog(cv, (190, 125), 64)
    hotbar(cv)
    d = ImageDraw.Draw(cv)
    mx, my = W - mini.width - 12, 8
    d.rectangle([mx - 3, my - 3, mx + mini.width + 2, my + mini.height + 2], fill=(40, 28, 24, 255))
    cv.alpha_composite(mini, (mx, my))
    d.rectangle([mx + 18, my + 8, mx + 30, my + 18], outline=(255, 255, 255, 255))
    save("100_visao_neblina", cv)


def scene_107():
    cv = base_farm(seed=7, wood_fence=False)
    rnd = random.Random(11)
    # rune fence (real sprite) along the field, scarecrow, torches
    for x in range(150, 330, 30):
        put(cv, grab(106, 29, 164, 47, 184), x, 140)
    put(cv, grab(106, 97, 160, 113, 185), 340, 140)
    put(cv, grab(106, 145, 162, 155, 184), 140, 140)
    # raiders eating a seedling + crop-lost icon
    put(cv, grab(106, 102, 7, 136, 30), 190, 110)
    put(cv, grab(106, 102, 99, 136, 125), 250, 100)
    put(cv, grab(106, 14, 40, 40, 61), 300, 96)
    put(cv, grab(106, 77, 195, 105, 215), 220, 108)
    put(cv, hero(4, 0), 120, 150)
    # night: multiply tint first, then ADD light glows (torches, lantern, rune fence, fireflies)
    cv = ImageChops.multiply(cv, Image.new("RGBA", (W, H), (92, 104, 178, 255)))
    glow = Image.new("RGB", (W, H), (0, 0, 0))

    def add_glow(im, x, y, k=0.75):
        rgb = im.convert("RGB").point(lambda v: int(v * k))
        glow.paste(ImageChops.add(glow.crop((int(x - im.width // 2), int(y - im.height // 2),
                                             int(x - im.width // 2) + im.width, int(y - im.height // 2) + im.height)), rgb),
                   (int(x - im.width // 2), int(y - im.height // 2)), im.getchannel("A"))

    for x in range(150, 330, 30):
        add_glow(prop(*GLOW["rune"]), x, 129, 0.3)
        add_glow(prop(*GLOW["torch"]), 340, 127, 0.35)
    add_glow(prop(*GLOW["lantern"]), 140, 130, 0.5)
    for _ in range(14):
        add_glow(prop(*rnd.choice(FIREFLY)), rnd.randrange(20, 460), rnd.randrange(40, 230), 1.0)
    cv = Image.fromarray(np.clip(np.asarray(cv.convert("RGB")).astype(int) + np.asarray(glow).astype(int), 0, 255).astype("uint8")).convert("RGBA")
    # raid timer bar + crop-lost icon HUD (HUD drawn after tint)
    bar(cv, W // 2 - 60, 8, 120, 6, 0.6, (230, 120, 60, 255))
    put(cv, grab(106, 77, 195, 105, 215), W // 2 - 70, 20)
    save("107_cena_defesa_fazenda", cv)


if __name__ == "__main__":
    scene_93()
    scene_97()
    scene_100()
    scene_107()
