"""Arabic title logo: the brush paints "هندباء" from right to left.

work/logo/in/<sprite>_<frame>.png (tools/utmt/exportlogo.csx, full 700x394 frames) -> work/logo/out/ (same names), put packed on one
new texture page (work/fonts/logo_page.png + logo_items.json) that tools/utmt/inject.csx adds to game.win. The game's own
pages stay untouched, so the release patch holds none of their art. The frames are mirrored, the Latin letters are removed and
hollow Arabic letters drawn in their place; sprLogo_2 ("A COLORFUL TALE") becomes "حكاية ملونة".

  uv run tools/build_logo.py [--sheet work/logo.png]
"""
import argparse
import json
import math
import sys
from pathlib import Path

import freetype
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from arabic_visual import shape  # noqa: E402

TTF = str(ROOT / "fonts/PlaypenSansArabic.ttf")
IN, OUT = ROOT / "work/logo/in", ROOT / "work/logo/out"
W, H, SS = 700, 394, 3
# right end of the Latin letters in frames 4.. (original, not mirrored coordinates)
XMAX = {4: 190, 5: 250, 6: 300, 7: 362, 8: 435, 9: 508, 10: 582}
# letters visible per frame: (count of full letters, scale of the next one that is popping up)
STEP = {4: (0, .55), 5: (1, .55), 6: (2, .6), 7: (3, .6), 8: (4, .6), 9: (5, .6), 10: (6, 0)}


def glyph_masks(text, size, weight):
    """[(mask, x)] per letter in reading order, one common canvas; x = left edge of the letter's advance"""
    face = freetype.Face(TTF)
    face.set_char_size(int(size * SS * 64))
    face.set_var_design_coords([weight])
    chars = [c if face.get_char_index(c) else "ء" for c, _ in shape(list(text))]
    out, pen = [], 0
    for c in chars:
        face.load_char(c, freetype.FT_LOAD_RENDER | freetype.FT_LOAD_NO_HINTING)
        g = face.glyph
        b = g.bitmap
        a = np.array(b.buffer, np.uint8).reshape(b.rows, b.pitch)[:, :b.width] if b.rows else np.zeros((1, 1), np.uint8)
        adv = g.advance.x / 64
        pen -= adv
        out.append((a, pen + g.bitmap_left, g.bitmap_top))
    return out, -pen


def layer(glyphs, width, centre, slope, scales):
    """draw the letters with scales[i] (0 = hidden) along a rising line; coverage on the supersampled canvas"""
    im = np.zeros((H * SS, W * SS), np.uint8)
    for (a, x, top), s in zip(glyphs, scales):
        if not s:
            continue
        g = Image.fromarray(a)
        cx = x + a.shape[1] / 2 + width / 2                 # relative to the word's centre
        cy = -top + a.shape[0] / 2
        if s != 1:
            g = g.resize((max(1, round(g.width * s)), max(1, round(g.height * s))), Image.LANCZOS)
        px = centre[0] * SS + cx - g.width / 2
        py = centre[1] * SS + cy - g.height / 2
        x0, y0 = round(px), round(py)
        im[y0:y0 + g.height, x0:x0 + g.width] = np.maximum(im[y0:y0 + g.height, x0:x0 + g.width], np.array(g))
    r = Image.fromarray(im).rotate(-math.degrees(math.atan(slope)), Image.BICUBIC, center=(centre[0] * SS, centre[1] * SS))
    return np.array(r)


def fat(mask, r):
    """dilate by r px (supersampled distance transform, round corners)"""
    return ndimage.distance_transform_edt(mask < 128) <= r * SS


def down(m):
    return np.array(Image.fromarray((m * 255).astype(np.uint8)).resize((W, H), Image.BOX))


def remove_latin(a, frame, alt=False):
    """alpha of the original frame without the letters of CHICORY"""
    xmax = XMAX.get(frame, 600)
    lab, n = ndimage.label(a > 40, np.ones((3, 3)))
    kill = np.zeros_like(a, bool)
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        comp = lab[sl] == i
        cy, cx = ndimage.center_of_mass(comp)
        cy, cx, h = cy + sl[0].start, cx + sl[1].start, sl[0].stop - sl[0].start
        band = 222 - .09 * (cx - 155)
        if comp.sum() > 230 and h > 22 and abs(cy - band) < 34 and 105 < cx < xmax and sl[1].stop < xmax + 25:
            kill[sl] |= comp
    if frame == 4:                                          # the first letter still touches the splash
        yy, xx = np.mgrid[:H, :W]
        kill |= (xx - 153) ** 2 + (yy - 223) ** 2 < 27 ** 2
    return np.where(ndimage.binary_dilation(kill, iterations=1), 0, a)


def logo(name, frame, glyphs, width):
    a = np.array(Image.open(IN / f"{name}_{frame}.png").convert("RGBA"))[..., 3]
    if frame < 4:
        return a[:, ::-1]
    rest = remove_latin(a, frame)[:, ::-1]
    full, pop = STEP.get(frame, (6, 0))
    scales = [1] * full + [pop] * (full < 6) + [0] * 6
    m = layer(glyphs, width, (W - 344, 227), .09, scales[:6])
    outer, inner = fat(m, 9.5), fat(m, 1.2)
    clear = down(fat(m, 14)) > 60                           # keep the small leaves off the letters
    lab, n = ndimage.label(rest > 40, np.ones((3, 3)))
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        comp = lab[sl] == i
        if comp.sum() < 900 and (comp & clear[sl]).any():
            rest[sl][comp | (ndimage.binary_dilation(comp) & (lab[sl] == 0))] = 0
    ring = down(outer & ~inner)
    hole = down(inner)
    rest = np.minimum(rest, 255 - hole)
    return np.maximum(rest, ring)


def subtitle(frame, glyphs, width, n):
    k = min(n, [0, 2, 4, 6, 8, 10, n, n, n, n][frame])
    pop = .5 if k < n else 0
    m = layer(glyphs, width, (W - 386, 339), .05, ([1] * k + [pop] + [0] * n)[:n])
    return down(fat(m, .6))


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    big, bw = glyph_masks("هندباء", 113, 800)
    sub, sw = glyph_masks("حكاية ملونة", 43, 800)
    for p in sorted(IN.glob("*.png")):
        name, frame = p.stem.rsplit("_", 1)
        a = subtitle(int(frame), sub, sw, len(sub)) if name == "sprLogo_2" else logo(name, int(frame), big, bw)
        im = np.zeros((H, W, 4), np.uint8)
        im[..., 3] = a
        Image.fromarray(im).save(OUT / p.name)
    pack()


def pack(size=(4096, 2048), pad=2):
    """logo_items.json: {sprite: [[x, y, w, h, target x, target y], ... per frame]}"""
    frames = []
    for p in OUT.glob("*.png"):
        im = Image.open(p)
        box = im.getbbox() or (0, 0, 2, 2)
        name, i = p.stem.rsplit("_", 1)
        frames.append((box[3] - box[1], name, int(i), box, im.crop(box)))
    page, items, x, y, row = Image.new("RGBA", size), {}, pad, pad, 0
    for h, name, i, box, im in sorted(frames, key=lambda f: (-f[0], f[1], f[2])):
        if x + im.width + pad > size[0]:
            x, y, row = pad, y + row + pad, 0
        assert y + h + pad <= size[1], "logo page is full"
        page.paste(im, (x, y))
        items.setdefault(name, {})[i] = [x, y, im.width, h, box[0], box[1]]
        x, row = x + im.width + pad, max(row, h)
    page.save(ROOT / "work/fonts/logo_page.png")
    (ROOT / "work/fonts/logo_items.json").write_text(json.dumps({n: [f[i] for i in range(len(f))] for n, f in items.items()}))
    print(f"logo_page.png: {len(frames)} frames, {y + row}/{size[1]} rows used")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet")
    s = ap.parse_args().sheet
    build()
    if s:
        fs = [("sprLogo", i) for i in range(3, 13)] + [("sprLogo", 17), ("sprLogo_alt", 17), ("sprLogo_alt", 18), ("sprLogo_2", 2), ("sprLogo_2", 9)]
        o = Image.new("RGB", (4 * 480, 4 * 275), (150, 170, 200))
        for i, (n, f) in enumerate(fs):
            m = Image.open(OUT / f"{n}_{f}.png").resize((480, 270), Image.LANCZOS)
            o.paste(m, (i % 4 * 480, i // 4 * 275), m)
        a, b = Image.open(OUT / "sprLogo_17.png"), Image.open(OUT / "sprLogo_2_9.png")
        a.alpha_composite(b)
        a = a.resize((480, 270), Image.LANCZOS)
        o.paste(a, (3 * 480, 3 * 275), a)
        o.save(s)
