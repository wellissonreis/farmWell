#!/usr/bin/env python3
"""Compose true-scale in-game mockups from real shipped sprites (processing only).

Canvas = game camera 480x270 on a 16px grid; sprites pasted at native size;
output = c_final.png (native) + b_final_ampliado.png (x4 nearest = 1920x1080).
Only simple rectangles (bars, fog, tint) are drawn; no new art.
"""
import glob
import random
from pathlib import Path

from PIL import Image, ImageDraw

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


def put(cv, im, x, y):
    """Paste with bottom-center anchor at (x, y)."""
    cv.alpha_composite(im, (int(x - im.width // 2), int(y - im.height)))


def hero(row, col):
    return grab(75, col * 48, row * 48, col * 48 + 48, row * 48 + 48)


def crop_cell(row, col):
    # crops sheet (101): 7 cols, centres measured on the sheet
    cx = [20, 42, 62, 85, 107, 130, 150][col]
    cy = [12, 30, 47, 64, 81, 96, 109, 122, 135, 147][row]
    return grab(101, cx - 10, cy - 9, cx + 10, cy + 9)


def icon(r, c):
    return grab(99, c * 51, r * 51, c * 51 + 51, r * 51 + 51)


def base_farm(seed=3):
    rnd = random.Random(seed)
    cv = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    grass = [tile(1, 3), tile(15, 5), tile(15, 8), tile(15, 2)]  # seam-free grass tiles
    for ty in range(0, 17):
        for tx in range(30):
            cv.alpha_composite(grass[rnd.choice([0, 0, 1, 2, 3])], (tx * T, ty * T))
    # dirt path along the bottom
    for tx in range(30):
        for ty in (12, 13):
            cv.alpha_composite(tile(11, 10), (tx * T, ty * T))
    # tilled field with real crop tiles (rows 13-15 of tileset)
    stages = [(0, 13), (1, 13), (2, 13), (3, 13), (5, 13), (6, 13), (7, 13), (9, 13), (10, 13), (11, 13),
              (1, 14), (2, 14), (6, 14), (10, 14)]
    for ty in range(3, 8):
        for tx in range(9, 22):
            if ty % 2 == 0:
                cv.alpha_composite(tile(0, 13), (tx * T, ty * T))
            else:
                cv.alpha_composite(tile(*rnd.choice(stages)), (tx * T, ty * T))
    # fence (row 9 of tileset)
    for tx in range(8, 23):
        cv.alpha_composite(tile(0 if tx % 2 else 1, 9), (tx * T, 8 * T))
    # flowers / bushes decor
    for _ in range(18):
        tx, ty = rnd.randrange(30), rnd.choice([0, 1, 2, 10, 11, 15, 16])
        cv.alpha_composite(tile(rnd.randrange(6), 12), (tx * T, ty * T))
    return cv


def objects_farm(cv):
    # barrel, sprinkler (84), chickens (85), cow
    put(cv, grab(84, 10, 10, 36, 40), 70, 120)
    put(cv, grab(84, 4, 130, 36, 164), 224, 130)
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
    cv = base_farm()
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
    cv = base_farm()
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
    cv = base_farm(seed=7)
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
    # night tint
    tint = Image.new("RGBA", (W, H), (30, 40, 110, 255))
    cv = Image.blend(cv, Image.alpha_composite(cv, Image.new("RGBA", (W, H), (0, 0, 0, 0))), 1)
    cv = Image.blend(cv, tint, 0.45)
    # raid timer bar + crop-lost icon HUD (HUD drawn after tint)
    bar(cv, W // 2 - 60, 8, 120, 6, 0.6, (230, 120, 60, 255))
    put(cv, grab(106, 77, 195, 105, 215), W // 2 - 70, 20)
    save("107_cena_defesa_fazenda", cv)


if __name__ == "__main__":
    scene_93()
    scene_97()
    scene_100()
    scene_107()
