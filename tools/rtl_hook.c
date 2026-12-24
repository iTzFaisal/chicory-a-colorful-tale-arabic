/* Right-to-left text for Chicory (GameMaker 2022.1 YYC runner, Switch update v262144).
 *
 * The CSV holds Arabic in LOGICAL order, letters already as presentation forms. The game wraps, measures and counts
 * characters on that logical text; these hooks only change the order in which finished lines are drawn.
 *
 * lines_hook  - end of the runner's line splitter (every draw_text* / string_width* call goes through it).
 *               Each finished line (0-terminated UTF-32) that holds Arabic is put into visual order in place.
 * text_hook   - start of gml_Script_draw_text_animate, which draws dialogue one character at a time: LTR runs
 *               (numbers, Latin names) are pre-reversed and brackets swapped inside the string.
 * draw_hook   - that script's per-character draw call: the character is mirrored around the block's centre, so the
 *               typewriter effect runs right to left and lines are right-aligned. Per-character effects (colour, shake)
 *               stay on their letters because the character index does not change.
 *
 * char_hook   - the effects that place a text letter by letter (title, overlay): string_char_at gives
 *               the letters from the other end.
 *
 * name_hook   - name entry screen, one slot per letter: slots are filled from the right when the name is Arabic.
 *
 * Only position-independent code, no data sections (tools/exefs_patch.py checks). */
typedef unsigned char u8;
typedef unsigned int u32;
typedef unsigned long long u64;

typedef struct { union { double d; int i; long long l; void *p; } v; int flags; u32 kind; } YYValue;      /* 0x10 */
typedef struct { char *s; int refs, size; } YYString;
typedef struct Line { struct Line *next; u32 *s; } Line;

typedef void (*SetString)(YYValue *, const char *);

enum { NEUTRAL, SEP, ET, DIGIT, LATIN, AR, BREAK };
enum { MAXCH = 1500 };

static int cls(u32 c)
{
    if (c >= '0' && c <= '9') return DIGIT;
    if ((c >= 'A' && c <= 'Z') || (c >= 'a' && c <= 'z') || (c >= 0xC0 && c < 0x250)) return LATIN;
    if ((c >= 0x600 && c < 0x700) || (c >= 0xFB50 && c < 0xFE00) || (c >= 0xFE70 && c < 0xFF00)) return AR;
    if (c == '.' || c == ',' || c == ':' || c == '/' || c == '-') return SEP;
    if (c == '%' || c == '$' || c == '+') return ET;
    if (c == '\n' || c == '\r' || c == '#') return BREAK;
    return NEUTRAL;
}

static int has_arabic(const u32 *s)
{
    for (; *s; s++)
        if (cls(*s) == AR) return 1;
    return 0;
}

static void reverse(volatile u32 *a, volatile u32 *b)            /* [a, b) */
{
    while (a < --b) { u32 t = *a; *a++ = *b; *b = t; }
}

/* s[0..n) is logical: reverse every left-to-right run (so that drawing the line right to left shows it correctly)
 * and swap brackets that stand in right-to-left text */
static void runs(volatile u32 *s, int n)
{
    int i = 0;
    while (i < n) {
        int c = cls(s[i]), start = i, end, latin, j;
        if (c == ET && i + 1 < n && cls(s[i + 1]) == DIGIT) c = DIGIT;              /* +5 */
        if (c != DIGIT && c != LATIN) {
            u32 g = s[i];
            if (g == '(') s[i] = ')';
            else if (g == ')') s[i] = '(';
            else if (g == '[') s[i] = ']';
            else if (g == ']') s[i] = '[';
            else if (g == '<') s[i] = '>';
            else if (g == '>') s[i] = '<';
            i++;
            continue;
        }
        latin = c == LATIN;
        for (end = j = i + 1; j < n; j++) {
            int k = cls(s[j]);
            if (k == LATIN) { latin = 1; end = j + 1; }
            else if (k == DIGIT) {
                /* "35 36" are two numbers in RTL order; "12:30", "1/2" are one */
                if (!latin && !(end == j || (end == j - 1 && cls(s[j - 1]) == SEP))) break;
                end = j + 1;
            } else if (k == ET && end == j) end = j + 1;                             /* 50% */
            else if (k == AR || k == BREAK) break;
        }
        reverse(s + start, s + end);
        i = end;
    }
}

__attribute__((section(".text.entry"), used)) void lines_hook(Line *l)
{
    for (; l; l = l->next) {
        int n = 0;
        if (!l->s || !has_arabic(l->s)) continue;
        while (l->s[n]) n++;
        runs(l->s, n);
        reverse(l->s, l->s + n);
    }
}

static int decode(const u8 *p, u32 *out)
{
    int n = 0;
    while (*p) {
        u32 c = *p++;
        int more = c >= 0xF0 ? 3 : c >= 0xE0 ? 2 : c >= 0xC0 ? 1 : 0;
        if (more) c &= 0x3F >> more;
        while (more-- && *p) c = c << 6 | (*p++ & 0x3F);
        if (n == MAXCH) return -1;
        out[n++] = c;
    }
    out[n] = 0;
    return n;
}

static const u8 *string_of(const YYValue *v)
{
    YYString *s = v->v.p;
    return (v->kind & 0xFFFFFF) == 1 && s ? (const u8 *)s->s : 0;
}

/* Arabic letters are 3-byte UTF-8 with lead byte 0xEF (presentation forms) or 2-byte D8..DB */
static int arabic_utf8(const u8 *p)
{
    for (; p && *p; p++) {
        if (*p >= 0xD8 && *p <= 0xDB) return 1;
        if (*p == 0xEF && ((p[1] >= 0xAD && p[1] <= 0xB7) || (p[1] >= 0xB9 && p[1] <= 0xBB))) return 1;
    }
    return 0;
}

__attribute__((section(".text.text_hook"), used)) void text_hook(YYValue *text, SetString set)
{
    u32 s[MAXCH + 1];
    u8 out[MAXCH * 3 + 1], *o = out;
    const u8 *p = string_of(text);
    int n, i;
    if (!arabic_utf8(p) || (n = decode(p, s)) < 0) return;
    runs(s, n);
    for (i = 0; i < n; i++) {
        u32 c = s[i];
        if (c < 0x80) *o++ = c;
        else if (c < 0x800) { *o++ = 0xC0 | c >> 6; *o++ = 0x80 | (c & 0x3F); }
        else if (c < 0x10000) { *o++ = 0xE0 | c >> 12; *o++ = 0x80 | (c >> 6 & 0x3F); *o++ = 0x80 | (c & 0x3F); }
        else return;
    }
    *o = 0;
    set(text, (char *)out);
}

static double number(const YYValue *v)
{
    int k = v->kind & 0xFFFFFF;
    return k == 7 ? (double)v->v.i : k == 10 ? (double)v->v.l : v->v.d;
}

__attribute__((section(".text.draw_hook"), used)) void draw_hook(YYValue *x, const YYValue *text, const YYValue *centre)
{
    if (arabic_utf8(string_of(text))) {
        x->v.d = 2 * number(centre) - number(x);
        x->kind = 0;
    }
}

/* args of string_char_at(text, index) -> the index to use; `mirrored` is scratch space */
__attribute__((section(".text.char_hook"), used)) const YYValue *char_hook(const YYValue *const *args, YYValue *mirrored)
{
    const u8 *p = string_of(args[0]);
    int n = 0;
    if (!arabic_utf8(p)) return args[1];
    for (; *p; p++)
        if ((*p & 0xC0) != 0x80) n++;
    mirrored->v.d = n + 1 - number(args[1]);
    mirrored->flags = 0;
    mirrored->kind = 0;
    return mirrored;
}

/* x of a slot, the name, room_width: the row of slots is centred in the room */
__attribute__((section(".text.name_hook"), used)) void name_hook(YYValue *x, const YYValue *name, const YYValue *width)
{
    if (arabic_utf8(string_of(name))) {
        x->v.d = number(width) - number(x);
        x->kind = 0;
    }
}
