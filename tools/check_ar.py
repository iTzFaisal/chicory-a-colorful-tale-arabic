r"""Validate Arabic translations against their English chunk.

  python check_ar.py text/ar_03.json [text/ar_04.json ...]          (pairs with text/chunk_NN.json)
  python check_ar.py --en text/en_ui.json text/ar_ui.json             (explicit English file, for single-file projects)

Options (set them once per game in the project's AGENTS.md so every run uses the same rules):
  --tokens REGEX       engine tags / placeholders that must be kept exactly (default: {...} and [...])
  --placeholders CHARS single characters that must keep their count (e.g. "$@" for Scribble games)
  --newline STR        line-break marker inside entries: "\\n" (default), "|", "~" ...
  --min-line N         minimum allowed line length (default 16)
  --slack F            Arabic line may be this factor longer than the longest English line (default 1.10)
  --charset FILE       UTF-8 file listing every character the mod's fonts can draw; anything else is an error
  --allow-latin WORDS  comma list of Latin words allowed in Arabic text (brand names, button names...)
  --ordered-keys KEYS  comma list of {key:..} token keys whose relative ORDER must stay as in English (colour/size/font
                       state tokens, open/close pairs: "c,s,f"); other tokens may move freely
  --keep REGEX         substrings that must survive unchanged (same multiset), e.g. number groups
                       '\[\d\](?:[./:\-]\[\d\])+' for "[0].[1]"
  --tashkeel-warn      demote tashkeel to a warning (default: error; only tanween fath is allowed)

Hard errors (exit 1): missing/extra ids, token or placeholder mismatch, ordered-key order changed, --keep groups
changed, more lines than English, pre-shaped text (presentation forms), bidi marks, Arabic-Indic digits, characters
outside --charset, tashkeel, taa marbuta inside a word (typical damage from a bulk replace).
Chunks may be {id: "en"}, {id: {"en": ...}} or [{"id": .., "en": ..}]; translations are {id: "ar"}.
Warnings: tatweel, line too long, token order changed, Latin words left, untranslated, emptied, suspicious repeats
("الال" word start, a letter three times in a row: usually a non-idempotent search/replace run twice).
"""
import argparse
import json
import os
import re
import sys
from collections import Counter

DEFAULT_TOKENS = r"\{[^{}]*\}|\[[^\[\]]*\]"
ALT = re.compile(r"\{([^{}|\[\]]*)\|([^{}|\[\]]*)\}")  # route alternative {route 0 text|route 1 text}
ARABIC = re.compile("[؀-ۿ]")
PRESHAPED = re.compile("[ﭐ-﷿ﹰ-﻿]")
BIDI = re.compile("[‎‏‪-‮⁦-⁩؜]")
TASHKEEL = re.compile("[ٌ-ْٰ]")  # tanween fath (U+064B) is allowed: حقًا، شكرًا
TAA_INSIDE = re.compile("ة[ء-ي]")  # ة is always word-final: "الأصليةية" = a replace pass applied twice
REPEATS = re.compile(r"(?:^|\s)الال(?!ت)|([ء-ي])\1\1")  # real words are الالت... (الالتزام); still only a warning
HARD_CHARS = {**{chr(c): "Arabic-Indic digit" for c in range(0x0660, 0x066a)},
              **{chr(c): "Persian digit" for c in range(0x06f0, 0x06fa)}}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ar", nargs="+")
    ap.add_argument("--en")
    ap.add_argument("--tokens", default=DEFAULT_TOKENS)
    ap.add_argument("--placeholders", default="")
    ap.add_argument("--newline", default="\\n")
    ap.add_argument("--min-line", type=int, default=16)
    ap.add_argument("--slack", type=float, default=1.10)
    ap.add_argument("--charset")
    ap.add_argument("--allow-latin", default="")
    ap.add_argument("--plural-keys", default="p", help="{key:a|b} tokens whose forms are translated; only the form count must match")
    ap.add_argument("--ordered-keys", default="", help="token keys whose relative order must match English, e.g. c,s,f")
    ap.add_argument("--keep", default=None, help="regex of substrings that must be kept unchanged (number groups...)")
    ap.add_argument("--tashkeel-warn", action="store_true", help="tashkeel is a warning instead of an error")
    ap.add_argument("--routes", help="{id: '0'|'1'|'01'}: allow {a|b} route alternatives on '01' ids (Astral Chain)")
    ap.add_argument("-q", "--quiet", action="store_true", help="only print the summary lines")
    a = ap.parse_args()
    a.routes = json.load(open(a.routes, encoding="utf-8")) if a.routes else None
    a.ordered = set(a.ordered_keys.split(",")) if a.ordered_keys else set()
    a.keep_rx = re.compile(a.keep) if a.keep else None
    sys.stdout.reconfigure(encoding="utf-8")
    a.tok = re.compile(a.tokens)
    a.nl = a.newline.encode().decode("unicode_escape")
    a.allowed = set(open(a.charset, encoding="utf-8").read()) | {" "} | set(a.nl) if a.charset else None
    a.latin_ok = {w.lower() for w in a.allow_latin.split(",") if w}
    a.plural = set(a.plural_keys.split(",")) if a.plural_keys else set()
    ok = True
    for p in a.ar:
        ok &= check(p, a)
    sys.exit(0 if ok else 1)


def load(p):
    """{id: "en"} | {id: {"en": ...}} | [{"id": .., "en": ..}, ...]  ->  {str(id): "en"}"""
    d = json.load(open(p, encoding="utf-8"))
    if isinstance(d, list):
        return {str(x["id"]): x["en"] for x in d}
    return {k: (v["en"] if isinstance(v, dict) and "en" in v else v) for k, v in d.items()}


def norm(tok, plural):
    """plural tokens are translated: compare them by key and number of forms only"""
    m = re.fullmatch(r"\{(\w+):(.*)\}", tok, re.S)
    if m and m.group(1) in plural:
        return "{%s:<%d forms>}" % (m.group(1), m.group(2).count("|") + 1)
    return tok


def check(ar_path, a):
    if a.en:
        en_path = a.en
    else:
        n = re.search(r"(\d+)\.json$", ar_path)
        if not n:
            print(f"{ar_path}: cannot pair with a chunk (use --en)")
            return False
        en_path = os.path.join(os.path.dirname(ar_path), f"chunk_{n.group(1)}.json")
    en, ar = load(en_path), json.load(open(ar_path, encoding="utf-8"))
    vis = lambda s: a.tok.sub("", s)  # noqa: E731
    hard, soft = [], []
    for k in en:
        if k not in ar:
            hard.append(f"{k}: missing")
    for k in ar:
        if k not in en:
            hard.append(f"{k}: unknown id")
    for k, e in en.items():
        t = ar.get(k)
        if t is None:
            continue
        if not isinstance(t, str):
            hard.append(f"{k}: not a string")
            continue
        if a.routes is not None and ALT.search(t):
            # route alternatives {route 0|route 1} (Astral Chain: Akira female/male); only on ids used by both routes
            if a.routes.get(k) != "01":
                hard.append(f"{k}: {{a|b}} route alternative on a line that is not shared by both routes")
            if "|" in ALT.sub("", t):
                hard.append(f"{k}: nested or unbalanced route alternative")
            v = [ALT.sub(lambda m, i=i: m.group(i + 1), t) for i in (0, 1)]
            if Counter(a.tok.findall(v[0])) != Counter(a.tok.findall(v[1])):
                hard.append(f"{k}: route alternatives differ in tokens")
            t = max(v, key=len)
        te = [norm(x, a.plural) for x in a.tok.findall(e)]
        ta = [norm(x, a.plural) for x in a.tok.findall(t)]
        if Counter(te) != Counter(ta):
            hard.append(f"{k}: tokens differ\n    en: {te}\n    ar: {ta}")
        elif te != ta:
            key = lambda x: (re.match(r"[\{<](/)?(\w+)", x) or [None, None, None])[2]  # noqa: E731
            oe = [x for x in te if key(x) in a.ordered]
            oa = [x for x in ta if key(x) in a.ordered]
            if oe != oa:
                hard.append(f"{k}: order of {sorted(a.ordered)} tokens changed\n    en: {oe}\n    ar: {oa}")
            else:
                soft.append(f"{k}: token order changed (fine for icons/names; not for open/close pairs)")
        if a.keep_rx and Counter(a.keep_rx.findall(e)) != Counter(a.keep_rx.findall(t)):
            hard.append(f"{k}: kept groups differ en={a.keep_rx.findall(e)} ar={a.keep_rx.findall(t)}")
        for ch in a.placeholders:
            if vis(e).count(ch) != vis(t).count(ch):
                hard.append(f"{k}: count of {ch!r} en={vis(e).count(ch)} ar={vis(t).count(ch)}")
        if e.strip() and not t.strip():
            soft.append(f"{k}: emptied (ok only on purpose, e.g. English ordinal suffixes 'st'/'nd')")
        v = vis(t)
        if PRESHAPED.search(v):
            hard.append(f"{k}: pre-shaped presentation forms (write plain logical Arabic; the build shapes it)")
        if BIDI.search(v):
            hard.append(f"{k}: bidi control marks (RLM/LRM/...)")
        bad = sorted({HARD_CHARS[c] for c in v if c in HARD_CHARS})
        if bad:
            hard.append(f"{k}: {', '.join(bad)}")
        if a.allowed is not None:
            miss = sorted({c for c in v if c not in a.allowed and c not in a.placeholders})
            if miss:
                hard.append(f"{k}: characters the font lacks {miss}")
        if "ـ" in v:
            soft.append(f"{k}: tatweel (fine only in بـ/لـ before a number or Latin word)")
        if TASHKEEL.search(v):
            (soft if a.tashkeel_warn else hard).append(
                f"{k}: tashkeel {sorted(set(TASHKEEL.findall(v)))} (only tanween fath: write تبًا not تبًّا, صنع not صُنع)")
        if TAA_INSIDE.search(a.tok.sub(" ", t)):        # a line-break token separates words
            hard.append(f"{k}: taa marbuta inside a word {TAA_INSIDE.findall(v)} (bulk replace applied twice?)")
        if REPEATS.search(v):
            soft.append(f"{k}: suspicious repeat (الال.../three equal letters): check for a doubled replace")
        le, la = e.split(a.nl), t.split(a.nl)
        if len(la) > len(le):
            hard.append(f"{k}: {len(la)} lines > {len(le)} in English")
        lim = max(a.min_line, int(max(len(vis(x)) for x in le) * a.slack + 0.999))
        for x in la:
            if len(vis(x)) > lim:
                soft.append(f"{k}: line {len(vis(x))} > {lim}: {x}")
        if ARABIC.search(t):
            words = [w for w in re.findall(r"[A-Za-z]{3,}", v) if w.lower() not in a.latin_ok]
            if words:
                soft.append(f"{k}: latin words {words}")
        elif t == e and re.search(r"[A-Za-z]{4,}", v):
            soft.append(f"{k}: untranslated (ok only for credits, names, dev strings)")
    if not a.quiet:
        for h in hard:
            print("ERROR", h)
        for s in soft:
            print("warn ", s)
    print(f"{ar_path}: {len(ar)}/{len(en)} entries, {len(hard)} errors, {len(soft)} warnings")
    return not hard


if __name__ == "__main__":
    main()
