"""Add Arabic presentation-form glyphs (Playpen Sans Arabic) to the game's five Latin fonts.

work/fonts/<font>.json + page_N.png (tools/utmt/exportfonts.csx) -> work/fonts/arabic_page.png + arabic_fonts.json

All fonts move to ONE new 2048x2048 texture page, one region per font: the original atlas region is copied to the
region's top-left corner (so the original glyph coordinates stay valid) and the Arabic cells are packed below it.
Arabic cells share the Latin baseline and may hang lower than the font's own cells (deep tails of the Arabic letters); an
ExeFS patch (LINE_H in exefs_patch.py) keeps the line height at the height of the original cells.

  uv run tools/build_fonts.py [--sheet work/fonts_ar.png]
"""
import argparse
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from glyph_render import Renderer, glyph_set  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TTF = str(ROOT / "fonts/PlaypenSansArabic.ttf")
PAGE, WIDTH, PAD = 2048, 1024, 2
# font: (weight, alef height in px). Baseline = bottom of the Latin H, measured from the atlas.
FONTS = {"ftDialog": (600, 33), "ftDialog_thin": (200, 36), "ftDialog_bold": (800, 27), "ftDialog_small": (500, 33), "ftDialog_tiny": (700, 31)}
COLUMN = {"ftDialog": 0, "ftDialog_thin": 0, "ftDialog_bold": 1, "ftDialog_small": 1, "ftDialog_tiny": 1}
EXTRA = "،؛؟"


def baseline(j, page):
    g = next(c for c in j["glyphs"] if c[0] == ord("H"))
    x, y = j["src"][0] + g[1], j["src"][1] + g[2]
    rows = np.nonzero(page[y:y + g[4], x:x + g[3], 3].max(1) > 90)[0]
    return int(rows[-1]) + 1, g[4]


def renderer(weight, alef):
    probe = Renderer(TTF, 100, weight)
    cov = probe.render("ا", 0)[0]
    r = np.nonzero(cov.max(1) > .4)[0]
    return Renderer(TTF, round(100 * alef / (r[-1] - r[0] + 1), 2), weight)


def cells(name, j, page):
    """{codepoint: (alpha [cell_h, w] u8, shift, offset)}"""
    weight, alef = FONTS[name]
    base, h = baseline(j, page)
    glyphs = glyph_set(EXTRA)
    while True:
        r = renderer(weight, alef)
        out, over, low = {}, 0, h - base
        for cp, (text, idx) in glyphs.items():
            cov, ox, by, adv = r.render(text, idx)
            rows = np.nonzero(cov.max(1) > .15)[0]
            over = max(over, by - rows[0] - base)
            low = max(low, rows[-1] + 1 - by)
            out[cp] = (cov, ox, by, adv)
        if over <= 0:
            break
        alef -= .5
    res, ch = {}, base + low
    for cp, (cov, ox, by, adv) in out.items():
        cell = np.zeros((ch, cov.shape[1]), np.float32)
        y = base - by
        a, b = max(0, y), min(ch, y + cov.shape[0])
        cell[a:b] = cov[a - y:b - y]
        cols = np.nonzero(cell.max(0) > .01)[0]
        x0, x1 = int(cols[0]), int(cols[-1]) + 1
        res[cp] = ((np.clip(cell[:, x0:x1], 0, 1) * 255).round().astype(np.uint8), adv, x0 - ox)
    print(f"{name}: weight {weight} alef {alef}px size {r.px} baseline {base}/{h} arabic cell {ch}")
    return res


def build():
    atlas = np.zeros((PAGE, PAGE, 4), np.uint8)
    atlas[..., :3] = 255
    meta, tops = {}, [0, 0]
    for name in FONTS:
        j = json.loads((ROOT / f"work/fonts/{name}.json").read_text(encoding="utf-8"))
        page = np.array(Image.open(ROOT / f"work/fonts/page_{j['page']}.png").convert("RGBA"))
        sx, sy, sw, _ = j["src"]
        col = COLUMN[name]
        left, top = col * WIDTH, tops[col]
        used = max(c[2] + c[4] for c in j["glyphs"]) + PAD
        atlas[top:top + used, left:left + sw] = page[sy:sy + used, sx:sx + sw]
        glyphs, x, y = [c[:7] for c in j["glyphs"]], PAD, used
        have = {c[0] for c in glyphs}
        new = cells(name, j, page)
        h = next(iter(new.values()))[0].shape[0]
        for cp, (a, adv, off) in sorted(new.items()):
            if cp in have:
                continue
            w = a.shape[1]
            if x + w + PAD > WIDTH:
                x, y = PAD, y + h + PAD
            atlas[top + y:top + y + h, left + x:left + x + w, 3] = a
            glyphs.append([cp, x, y, w, h, adv, off])
            x += w + PAD
        height = y + h + PAD
        meta[name] = {"region": [left, top, WIDTH, height], "glyphs": sorted(glyphs)}
        tops[col] += height
    assert max(tops) <= PAGE, f"page overflow: {tops}"
    logo = place_logo(atlas, tops)
    (ROOT / "work/fonts/logo_items.json").write_text(json.dumps(logo))
    Image.fromarray(atlas).save(ROOT / "work/fonts/arabic_page.png")
    (ROOT / "work/fonts/arabic_fonts.json").write_text(json.dumps(meta))
    print(f"arabic_page.png: {tops}/{PAGE} rows used")


def place_logo(atlas, tops):
    """logo subtitle frames (tools/build_logo.py) into the free space: [frame, x, y, w, h, target x, target y]"""
    out, x, y, row = [], PAD, tops[0] + PAD, 0
    for i in range(10):
        im = np.array(Image.open(ROOT / f"work/logo/out/sprLogo_2_{i}.png"))
        ys, xs = np.nonzero(im[..., 3])
        x0, x1, y0, y1 = (xs.min(), xs.max() + 1, ys.min(), ys.max() + 1) if len(xs) else (0, 2, 0, 2)
        w, h = int(x1 - x0), int(y1 - y0)
        if x + w + PAD > WIDTH:
            x, y, row = PAD, y + row + PAD, 0
        assert y + h + PAD <= PAGE, "no room for the logo subtitle"
        atlas[y:y + h, x:x + w] = im[y0:y1, x0:x1]
        out.append([i, x, y, w, h, int(x0), int(y0)])
        x, row = x + w + PAD, max(row, h)
    return out


def draw(name, text, meta=None, atlas=None, bg=(40, 60, 110)):
    """a string through the built font, laid out like the game + hook: list of lines -> image"""
    from arabic_visual import convert
    meta = meta or json.loads((ROOT / "work/fonts/arabic_fonts.json").read_text())
    atlas = atlas if atlas is not None else Image.open(ROOT / "work/fonts/arabic_page.png")
    f = meta[name]
    g = {c[0]: c for c in f["glyphs"]}
    lines = [convert(t, token_re=None) for t in text.split("\n")]
    missing = {c for t in lines for c in t if ord(c) not in g}
    if missing:
        print("MISSING", name, sorted(missing))
    lines = [[g[ord(c)] for c in t if ord(c) in g] for t in lines]
    widths = [sum(c[5] for c in t) for t in lines]
    h = f["glyphs"][0][4]
    im = Image.new("RGBA", (max(widths) + 20, h * len(lines) + 20), bg + (255,))
    for i, t in enumerate(lines):
        x = im.width - 10 - widths[i]
        for c in t:
            gx, gy = f["region"][0] + c[1], f["region"][1] + c[2]
            im.alpha_composite(atlas.crop((gx, gy, gx + c[3], gy + c[4])), (max(0, x + c[6]), 2 + h * i))
            x += c[5]
    return im


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--sheet")
    a = ap.parse_args()
    build()
    if a.sheet:
        t = "مرحباً Hello! أنا هندباء، حاملة الفرشاة. لا تلمس الأشياء؟ (35) جميع ضيوف"
        ims = [draw(n, t) for n in FONTS]
        out = Image.new("RGB", (max(i.width for i in ims), sum(i.height + 8 for i in ims)), (40, 60, 110))
        y = 0
        for i in ims:
            out.paste(i.convert("RGB"), (out.width - i.width, y))
            y += i.height + 8
        out.save(a.sheet)
