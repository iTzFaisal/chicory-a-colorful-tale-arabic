"""work/rom/data/text.csv -> text/chunk_NN.json: the English script in file order (= conversation order) with context.

[{"id", "en", "sp": speaker code, "note": developer note, "pg": 1}]   pg = the French/Italian/Portuguese text has forms for
the player's gender, so the Arabic probably needs them too. Game content: git-ignored. Never re-split after translating.

  uv run tools/make_chunks.py [--max 12500]
"""
import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textcsv  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def rows():
    for r in textcsv.english(textcsv.parse((ROOT / "work/rom/data/text.csv").read_bytes())).values():
        if r[0].startswith("PLACEHOLDER"):
            continue
        d = {"id": r[0], "en": r[1]}
        if r[2]:
            d["sp"] = r[2]
        if r[3].strip():
            d["note"] = " ".join(r[3].split())
        if any(len(r) > c and (r[c].count("$") == 2 or "{g" in r[c]) for c in (5, 7, 10)):
            d["pg"] = 1
        yield d


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=12500)
    a = ap.parse_args()
    chunks, size = [[]], 0
    for d in rows():
        n = len(re.sub(r"\{[^{}]*\}|\|", "", d["en"]))
        # do not cut a conversation unless the chunk is far over its size
        if size + n > a.max and (d.get("sp") != chunks[-1][-1].get("sp") or size > a.max * 1.15):
            chunks.append([])
            size = 0
        chunks[-1].append(d)
        size += n
    for i, c in enumerate(chunks):
        lines = ",\n".join(json.dumps(d, ensure_ascii=False) for d in c)
        (ROOT / f"text/chunk_{i:02d}.json").write_text("[\n" + lines + "\n]\n", encoding="utf-8", newline="\n")
    print(len(chunks), "chunks", [len(c) for c in chunks])
