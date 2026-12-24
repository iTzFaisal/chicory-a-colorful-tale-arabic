"""dist/iTzFaisal-Arabic (the tested build) -> patches/: binary patches against the original game files + manifest.json

  uv run tools/build_mod.py                              # first, after any change to text/ or tools/
  uv run --with bsdiff4 python tools/make_patches.py

The ExeFS patch is entirely ours. Ends by running the installer's own code on work/rom
and comparing the result with dist.
"""
import hashlib
import json
import shutil
import sys
from pathlib import Path

import bsdiff4

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "installer")]
import install  # noqa: E402

ROM, DIST, OUT = ROOT / "work/rom", ROOT / "dist/iTzFaisal-Arabic", ROOT / "patches"
GAME_VERSION = "1.0.4"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def segments(path, old, new):
    """[(old start, old end, new start, new end)]: game.win split at its big data chunks, other files whole"""
    if not path.endswith("game.win"):
        return [(0, len(old), 0, len(new))]

    def cuts(data):
        out, o = {}, 8
        while o < len(data):
            out[data[o:o + 4]] = o
            o += 8 + int.from_bytes(data[o + 4:o + 8], "little")
        return [0, out[b"TXTR"], out[b"AUDO"], len(data)]
    a, b = cuts(old), cuts(new)
    return [(a[i], a[i + 1], b[i], b[i + 1]) for i in range(3)]


def main():
    shutil.rmtree(OUT, ignore_errors=True)
    entries = []
    for p in sorted(x for x in (DIST / "romfs").rglob("*") if x.is_file()):
        path, new = p.relative_to(DIST / "romfs").as_posix(), p.read_bytes()
        src = ROM / path
        old = src.read_bytes() if src.exists() else b""
        e = {"path": path, "source": sha(old) if src.exists() else None, "sha256": sha(new), "segments": []}
        for i, (a, b, c, d) in enumerate(segments(path, old, new)):
            name = None
            if old[a:b] != new[c:d]:
                name = f"{path}.{i}.bsdiff"
                q = OUT / name
                q.parent.mkdir(parents=True, exist_ok=True)
                q.write_bytes(bsdiff4.diff(old[a:b], new[c:d]))
                print(f"  {name}: {q.stat().st_size // 1024} KB", flush=True)
            e["segments"].append([a, b, name])
        entries.append(e)
    ips, = (DIST / "exefs").glob("*.ips")
    shutil.copy(ips, OUT / ips.name)
    m = {"mod": install.MOD_NAME, "title_id": install.TITLE_ID, "game_version": GAME_VERSION, "build_id": ips.stem,
         "ips": {"file": ips.name, "sha256": sha(ips.read_bytes())}, "files": entries}
    (OUT / "manifest.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

    built = install.build_files(ROM, print)
    want = {p.relative_to(DIST).as_posix(): p.read_bytes() for p in DIST.rglob("*") if p.is_file()}
    assert built == want, "the installer's result differs from dist"
    size = sum(p.stat().st_size for p in OUT.rglob("*") if p.is_file())
    print(f"{len(entries)} patches + {ips.name}, {size // 1024} KB; the installer's result equals dist")


if __name__ == "__main__":
    main()
