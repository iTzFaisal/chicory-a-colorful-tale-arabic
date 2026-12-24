"""Build the mod: work/rom (dump of update v262144) + text/ar_*.json + fonts -> dist/iTzFaisal-Arabic

  uv run tools/build_mod.py                 # everything
  uv run tools/build_mod.py --only text     # parts: text, win (fonts + images in game.win), exefs
  uv run tools/build_mod.py --test F.json   # only the strings in F.json (proofs, calibration)

Needs work/rom (romfs), and work/utmt/UndertaleModCli.exe (UndertaleModTool CLI 0.9.2) for the win part.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import exefs_patch  # noqa: E402
import textcsv  # noqa: E402

ROM, WORK, DIST = ROOT / "work/rom", ROOT / "work", ROOT / "dist/iTzFaisal-Arabic"
UTMT = WORK / "utmt/UndertaleModCli.exe"


def load_arabic():
    ar = {}
    for p in sorted((ROOT / "text").glob("ar_*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        assert not set(d) & set(ar), f"{p.name}: ids translated twice"
        ar.update(d)
    fix = ROOT / "text/fixups.json"
    if fix.exists():
        f = json.loads(fix.read_text(encoding="utf-8"))
        for a, b in f.get("replace", []):
            ar = {k: v.replace(a, b) for k, v in ar.items()}
        ar.update(f.get("id", {}))
    return ar


def build_text(ar):
    data = (ROM / "data/text.csv").read_bytes()
    en = textcsv.english(textcsv.parse(data))
    missing = [k for k in en if k not in ar]
    out = textcsv.apply(data, ar)
    p = DIST / "romfs/data/text.csv"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_bytes(out)
    print(f"text.csv: {len(ar)} strings, {len(missing)} untranslated", missing[:10])
    fonts = WORK / "fonts/arabic_fonts.json"
    if fonts.exists():
        have = set.intersection(*({g[0] for g in f["glyphs"]} for f in json.loads(fonts.read_text()).values()))
        used = {c for v in ar.values() for c in re.sub(r"\{[^{}]*\}", "", textcsv.shape_text(v))}
        print("characters missing from a font:", sorted(c for c in used if ord(c) not in have) or 0)


def utmt(*args):
    r = subprocess.run([str(UTMT), "load", *map(str, args)], env={**os.environ, "CH_WORK": str(WORK)}, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode or "rror" in r.stdout:
        sys.exit(r.stdout + r.stderr)
    return r.stdout


def build_win():
    import build_fonts
    import build_logo
    win, out = ROM / "game.win", DIST / "romfs/game.win"
    if not (WORK / "fonts/ftDialog.json").exists():
        utmt(win, "-s", HERE / "utmt/exportfonts.csx")
    if not (WORK / "logo/in/sprLogo_0.png").exists():
        utmt(win, "-s", HERE / "utmt/exportlogo.csx")
    build_logo.build()
    build_fonts.build()
    out.parent.mkdir(parents=True, exist_ok=True)
    log = utmt(win, "-s", HERE / "utmt/inject.csx", "-o", out, "-f")
    print("\n".join(x for x in log.splitlines() if "glyphs" in x or "sprite" in x))
    print("game.win:", out.stat().st_size)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=("text", "win", "exefs"))
    ap.add_argument("--test")
    a = ap.parse_args()
    if a.only in (None, "win"):
        build_win()
    if a.only in (None, "text"):
        build_text(json.loads(Path(a.test).read_text(encoding="utf-8")) if a.test else load_arabic())
    if a.only in (None, "exefs"):
        exefs_patch.write(DIST / "exefs")
