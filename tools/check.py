"""Check text/ar_NN.json against text/chunk_NN.json.   uv run tools/check.py [NN ...] [-q]   (must show 0 errors)"""
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import textcsv  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
TAG = re.compile(r"\{[^{}]*\}")
GENDER = re.compile(r"\{(?:g|gs):([^{}]*)\}")
AR = re.compile(r"[\u0621-\u064a]")
TASHKEEL = re.compile(r"[\u064c-\u0652\u0670]")
LATIN_OK = re.compile(r"\b(?:Joy-Con|Nintendo|Switch|Steam|Google|Discord|Twitter|Finji|Greg|Alexis|Lena|Em|Madeline|HD|OK|ZL|ZR|SL|SR|DLC|BGM|Pro)\b")
FONTS = ROOT / "work/fonts/arabic_fonts.json"
HAVE = set.intersection(*({g[0] for g in f["glyphs"]} for f in json.loads(FONTS.read_text()).values())) if FONTS.exists() else None


def visible(s):
    return re.sub(r"\||\\n|[#~]", "", TAG.sub("", s))


def tags(s):
    return collections.Counter(t for t in TAG.findall(s) if not GENDER.fullmatch(t))


def check(en, ar):
    err, warn = [], []
    if not isinstance(ar, str) or not ar.strip():
        return ["empty"], []
    if ar.count("$") not in (0, 2) and "$" not in en:
        err.append("$ needs exactly 3 variants: masculine$feminine$neutral")
    if "$" in ar and GENDER.search(ar):
        err.append("use either $ or {g:}, not both")
    for g in GENDER.findall(ar):
        if g.count(",") != 2 or not all(p.strip() for p in g.split(",")):
            err.append("{g:} needs 3 forms separated by ASCII commas")
    if re.search(r"\w\{gs?:|\{gs?:[^{}]*\}\w", re.sub(r"[وفبكل]ـ(?=\{g)", "", ar)):
        err.append("letters glued to {g:...}: put the whole word inside each form")
    parts = ar.split("$")
    ens = en.split("$")
    for i, p in enumerate(parts):
        e = ens[i] if len(ens) == len(parts) else ens[0]
        if tags(p) != tags(e):
            err.append(f"tags differ{f' in variant {i + 1}' if len(parts) > 1 else ''}: missing {dict(tags(e) - tags(p))} extra {dict(tags(p) - tags(e))}")
        for t in ("#", "\\n", "~"):
            if TAG.sub("", p).count(t) != TAG.sub("", e).count(t):
                err.append(f"number of {t} differs")
        if abs(p.count("|") - e.count("|")) > 1:
            warn.append(f"pauses | {e.count('|')} -> {p.count('|')}")
        v, w = visible(p), visible(e)
        if len(v) > 40 and len(v) > 1.3 * len(w):
            warn.append(f"long: {len(w)} -> {len(v)}")
        if (e[:1] == " ") != (p[:1] == " ") or (e[-1:] == " ") != (p[-1:] == " "):
            err.append("leading/trailing space must match")
        if len(re.findall("[<>]", TAG.sub("", p))) != len(re.findall("[<>]", TAG.sub("", e))):
            err.append("number of arrows < > differs")
        if re.search(r"[A-Za-z]{3}", w) and not AR.search(v) and v != w:
            err.append("no Arabic")
        if v == w and re.search(r"[A-Za-z]{3}", w):
            warn.append("left in English")
        elif re.search(r"[A-Za-z]{2}", LATIN_OK.sub("", v)):
            warn.append("Latin word")
    if TASHKEEL.search(ar):
        err.append("tashkeel (only tanween fath is allowed)")
    if re.search(r"[\u0660-\u0669\u06f0-\u06f9]", ar):
        err.append("use digits 0-9")
    if re.search(r"[\u200b-\u200f\u202a-\u202e\u2066-\u2069\ufeff]", ar):
        err.append("invisible characters")
    if AR.search(ar) and re.search(r"(?<!\d)[,;?](?!\d)", TAG.sub("", ar)):
        err.append("use Arabic punctuation ، ؛ ؟")
    if re.search(r"ـ(?!\{|[A-Za-z0-9\"|])", ar):
        err.append("tatweel only before a tag, digit or Latin word")
    if re.search(r"ة[\u0621-\u064a]|(?<![\u0621-\u064a])الال", ar):
        warn.append("suspicious spelling")
    if HAVE:
        miss = {c for c in textcsv.TOKEN.sub("", textcsv.shape_text(ar)) if ord(c) not in HAVE and c != "$"}
        if miss - set(en):
            err.append(f"not in the font: {sorted(miss)}")
    return err, warn


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    quiet = "-q" in sys.argv
    want = [a for a in sys.argv[1:] if a.isdigit()]
    total = [0, 0]
    seen = collections.defaultdict(lambda: collections.defaultdict(list))
    for c in sorted((ROOT / "text").glob("chunk_*.json")):
        n = c.stem[-2:]
        p = ROOT / f"text/ar_{n}.json"
        if want and n not in want or not want and not p.exists():
            continue
        src, ne, nw = json.loads(c.read_text(encoding="utf-8")), 0, 0
        ar = json.loads(p.read_text(encoding="utf-8"), object_pairs_hook=lambda x: dict(x) if len(dict(x)) == len(x) else sys.exit(f"{p}: duplicate ids"))
        ids = [d["id"] for d in src]
        for bad, what in ((set(ids) - set(ar), "missing ids"), (set(ar) - set(ids), "unknown ids")):
            if bad:
                ne += len(bad)
                print(f"ERROR ar_{n}: {what}: {sorted(bad)[:20]}")
        for d in src:
            if d["id"] in ar:
                e, w = check(d["en"], ar[d["id"]])
                ne += len(e)
                nw += len(w)
                seen[d["en"]][ar[d["id"]]].append(d["id"])
                for kind, ms in (("ERROR", e), ("warn", [] if quiet else w)):
                    for m in ms:
                        print(f"{kind} {d['id']}: {m}\n    {d['en']}\n    {ar[d['id']]}")
        print(f"ar_{n}: {len(ar)}/{len(ids)} entries, {ne} errors, {nw} warnings")
        total[0] += ne
        total[1] += nw
    if not want and not quiet:
        for en, v in seen.items():
            if len(v) > 1 and len(visible(en)) > 3:
                print("INCONSISTENT", en, "=>", {a: i for a, i in v.items()})
    print("TOTAL errors", total[0], "warnings", total[1])
    sys.exit(bool(total[0]))
