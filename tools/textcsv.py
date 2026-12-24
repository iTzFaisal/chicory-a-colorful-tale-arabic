"""data/text.csv: every string of the game, one row per lineID, one column per language. English is replaced by Arabic.

Arabic is written in LOGICAL order with the letters already joined (presentation forms); the ExeFS hooks turn finished
lines right-to-left (tools/rtl_hook.c). Inline markup is transparent for joining, line breaks and spaces are not.
"""
import csv
import io
import re

from arabic_visual import ARABIC, CONTROL, HARAKAT, shape

ENGLISH, SPEAKER, NOTES = 1, 2, 3
# {tag}, pause |, line break # or \n (two characters), new bubble ~, no-break space _
TOKEN = re.compile(r"\{[^{}]*\}|\||\\n|[#~_]")
GENDER = re.compile(r"\{(g|gs):([^{}]*)\}")
VISIBLE = re.compile(r"\{(name|data [^{}]*|\d*)\}")       # replaced by text: letters do not join across it


def parse(data):
    rows = list(csv.reader(io.StringIO(data.decode("utf-8"), newline="")))
    assert rows[0][:4] == ["*lineID", "English", "*SPEAKER", "*NOTES"], rows[0]
    return rows


def dump(rows):
    o = io.StringIO(newline="")
    csv.writer(o, lineterminator="\r\n").writerows(rows)
    return o.getvalue().encode("utf-8")


def english(rows):
    """{lineID: row} of the translatable rows, in file order"""
    out = {}
    for r in rows[3:]:
        if r[0] and r[ENGLISH].strip():
            assert r[0] not in out, r[0]
            out[r[0]] = r
    return out


def expand_gender(text):
    """The game cuts a {g:masc,fem,neutral} option at its first space (seen in game: "حامل فرشاة" -> "حامل"), so a line
    with such an option becomes three whole versions, masc$fem$neutral, like the official French and Italian."""
    if not any(" " in m[2] for m in GENDER.finditer(text)):
        return text
    assert "$" not in text, text
    out = []
    for i in range(3):
        def pick(m):
            options = m[2].split(",")
            assert len(options) == 3, text
            return options[i]
        out.append(GENDER.sub(pick, text))
    return "$".join(out)


def shape_text(text):
    """logical Arabic with markup -> same text with presentation forms"""
    if not ARABIC.search(text):
        return text
    text = HARAKAT.sub("", CONTROL.sub("", text))
    chars, marks, pos = [], {}, 0             # marks: index in chars -> markup that stands before that character
    for m in list(TOKEN.finditer(text)) + [None]:
        chars += text[pos:m.start() if m else len(text)]
        if m is None:
            break
        t = m.group(0)
        g = GENDER.fullmatch(t)
        if g:
            chars.append("\ufffc" + "{%s:%s}" % (g[1], ",".join(shape_text(p) for p in g[2].split(","))))
        elif t in ("#", "~", "_", "\\n") or VISIBLE.fullmatch(t):
            chars.append("\ufffc" + t)
        else:
            marks.setdefault(len(chars), []).append(t)
        pos = m.end()
    out, done = [], 0

    def flush(upto):
        nonlocal done
        while done <= upto:
            out.extend(marks.get(done, []))
            done += 1

    for c, i in shape(chars):
        flush(i)
        out.append(c[1:] if c[0] == "\ufffc" else c)
    flush(len(chars))
    return "".join(out)


def apply(data, arabic):
    """text.csv bytes + {lineID: logical Arabic} -> new text.csv bytes"""
    rows = parse(data)
    en = english(rows)
    unknown = set(arabic) - set(en)
    assert not unknown, f"ids not in the game: {sorted(unknown)[:5]}"
    for k, v in arabic.items():
        en[k][ENGLISH] = shape_text(expand_gender(v))
    # the header must stay "English": the game looks it up by that name and hangs at boot without it
    return dump(rows)
