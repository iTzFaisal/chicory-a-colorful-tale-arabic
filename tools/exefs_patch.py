"""ExeFS patch (IPS32) that lays out Arabic right-to-left. Game update v262144 only (BUILD_ID). Contains only our code.

tools/rtl_hook.c is compiled (zig cc, freestanding) into the body of a script that belongs to a debug object which
never appears in the game (objStringchecker; .text has only 176 bytes of padding). Compiled code is kept in
tools/rtl_hook.bin/.json, so the mod builds without zig.

  uv run --with ziglang tools/exefs_patch.py --compile     # rtl_hook.c -> rtl_hook.bin + rtl_hook.json (entry points)
  uv run tools/exefs_patch.py [--out DIR]                  # -> DIR/<BUILD_ID>.ips
"""
import argparse
import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
BUILD_ID = "5D58CE70122F7024CA79114E036239B3A020CF34"
CAVE, CAVE_END = 0x465830, 0x4695A0     # scripts of objStringchecker, from string_gendered_gml_Object_objStringchecker_Step_0
SET_STRING = 0x2B74790                  # YYSetString(RValue*, const char*)
CALL_BUILTIN = 0x2B6E140                # YYGML_CallLegacyFunction(self, other, result, argc, id, args)

LINES = 0x2C01E8C                       # line splitter, common epilogue. x22 is garbage on the "unable to fit" exit, but
                                        # [sp, #0x18] always holds the line list {next, u32*} ...
EMPTY = 0x2C01E84                       # ... except for empty strings, which enter the epilogue from here
TEXT = 0xF8734                          # draw_text_animate, after string_Hash_to_newline; sp+0x320 = text
DRAW = 0xFAC28                          # draw_text_animate, bl CALL_BUILTIN (draw_text_transformed_colour)
LINE_H = (0x2BA5EA0, 0x2BA6058)         # font loader: line height = max(glyph height); see patches()
NAME = 0xDBA6D4                         # objNameentry Draw, bl CALL_BUILTIN (string_length(name)) in the slot loop
CHARS = (0xE14D64, 0x236C9AC)           # objTitle Draw, objOverlay Draw: bl CALL_BUILTIN (string_char_at)
WIGGLE = 0x44CF50                       # draw_text_wiggle (item popup), bl CALL_BUILTIN (draw_text_transformed)
GENDER = 0x2DF1D8                       # gendered_language(), start of "return false": jumps to "return true", so the game asks for
                                        # the player's gender and uses masculine$feminine$neutral lines
ORIG = {LINES: 0xA9484FF4,              # ldp x20, x19, [sp, #0x80]
        EMPTY: 0xB90002FF,              # str wzr, [x23]
        TEXT: 0x528002C8,               # mov w8, #0x16
        DRAW: 0x94000000 | (CALL_BUILTIN - DRAW) // 4 & 0x3FFFFFF,
        NAME: 0x94000000 | (CALL_BUILTIN - NAME) // 4 & 0x3FFFFFF,
        GENDER: 0x52800228,
        **{a: 0x94000000 | (CALL_BUILTIN - a) // 4 & 0x3FFFFFF for a in (*CHARS, WIGGLE)},
        **{a: 0x6B0B019F for a in LINE_H}}   # cmp w12, w11


def compile_hook():
    with tempfile.TemporaryDirectory() as d:
        o = Path(d) / "h.o"
        subprocess.run([sys.executable, "-m", "ziglang", "cc", "-target", "aarch64-freestanding-none", "-Os", "-ffreestanding",
                        "-fno-builtin", "-fno-strict-aliasing", "-fno-stack-protector", "-fno-sanitize=all", "-fno-unwind-tables",
                        "-fno-asynchronous-unwind-tables", "-ffunction-sections", "-Wall", "-c", str(HERE / "rtl_hook.c"),
                        "-o", str(o)], check=True)
        b = o.read_bytes()
    shoff, = struct.unpack_from("<Q", b, 0x28)
    shentsize, shnum, shstr = struct.unpack_from("<HHH", b, 0x3A)
    sh = [struct.unpack_from("<IIQQQQIIQQ", b, shoff + i * shentsize) for i in range(shnum)]

    def name(s):
        return b[sh[shstr][4] + s[0]:].split(b"\0")[0].decode()

    code = {name(s): (i, b[s[4]:s[4] + s[5]]) for i, s in enumerate(sh) if s[2] & 4 and s[5]}
    alloc = [name(s) for s in sh if s[2] & 2 and s[5] and not s[2] & 4 and not name(s).startswith((".eh_frame", ".ARM"))]
    assert not alloc, f"hook needs data sections {alloc}: not supported"
    base, blob = {}, bytearray()
    for n, (i, data) in code.items():
        base[i] = len(blob)
        blob += data
    sym = next(s for s in sh if s[1] == 2)
    syms = [struct.unpack_from("<IBBHQQ", b, sym[4] + k * 24) for k in range(sym[5] // 24)]
    for s in sh:
        if s[1] == 4 and s[7] in base:
            for k in range(s[5] // 24):
                off, info, add = struct.unpack_from("<QQq", b, s[4] + k * 24)
                assert info & 0xFFFFFFFF in (282, 283), f"relocation type {info & 0xFFFFFFFF}"
                _, _, _, shndx, val, _ = syms[info >> 32]
                at = base[s[7]] + off
                d = (base[shndx] + val + add - at) // 4
                w = struct.unpack_from("<I", blob, at)[0]
                struct.pack_into("<I", blob, at, w & 0xFC000000 | d & 0x3FFFFFF)
    strtab = sh[sym[6]][4]
    entry = {}
    for n, info, _, shndx, val, _ in syms:
        nm = b[strtab + n:].split(b"\0")[0].decode()
        if nm in ("lines_hook", "text_hook", "draw_hook", "name_hook", "char_hook"):
            entry[nm] = base[shndx] + val
    assert len(entry) == 5
    (HERE / "rtl_hook.bin").write_bytes(blob)
    (HERE / "rtl_hook.json").write_text(json.dumps(entry))
    print(f"rtl_hook.bin: {len(blob)} bytes of {CAVE_END - CAVE - 0x180}", entry)


def branch(frm, to, link=False):
    return struct.pack("<I", (0x94000000 if link else 0x14000000) | ((to - frm) // 4 & 0x3FFFFFF))


def patches():
    """[(offset in the decompressed image, bytes)]"""
    from keystone import KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN, Ks
    ks = Ks(KS_ARCH_ARM64, KS_MODE_LITTLE_ENDIAN)
    fn = (HERE / "rtl_hook.bin").read_bytes()
    e = json.loads((HERE / "rtl_hook.json").read_text())
    body = CAVE + 0x180                 # stubs first, compiled code after them
    src = f"""
        ldr  x0, [sp, #0x18]
        ldr  x0, [x0]
        bl   #{body + e['lines_hook']:#x}
        ldp  x20, x19, [sp, #0x80]
        b    #{LINES + 4:#x}
    text:
        add  x0, sp, #0x320
        adrp x1, #{SET_STRING & ~0xFFF:#x}
        add  x1, x1, #{SET_STRING & 0xFFF:#x}
        bl   #{body + e['text_hook']:#x}
        mov  w8, #0x16
        b    #{TEXT + 4:#x}
    draw:
        stp  x0, x1, [sp, #-0x40]!
        stp  x2, x3, [sp, #0x10]
        stp  x4, x5, [sp, #0x20]
        str  x30, [sp, #0x30]
        ldr  x0, [x5]
        add  x1, sp, #0x360
        add  x2, sp, #0x3a0
        bl   #{body + e['draw_hook']:#x}
        ldr  x30, [sp, #0x30]
        ldp  x4, x5, [sp, #0x20]
        ldp  x2, x3, [sp, #0x10]
        ldp  x0, x1, [sp], #0x40
        b    #{CALL_BUILTIN:#x}
    empty:
        str  wzr, [x23]
        str  x23, [x22, #0x18]
        str  x22, [sp, #0x18]
        b    #{LINES:#x}
    name:
        stp  x0, x1, [sp, #-0x40]!
        stp  x2, x3, [sp, #0x10]
        stp  x4, x5, [sp, #0x20]
        str  x30, [sp, #0x30]
        add  x0, sp, #0x5c8
        ldr  x1, [x5]
        add  x2, sp, #0x5f8
        bl   #{body + e['name_hook']:#x}
        ldr  x30, [sp, #0x30]
        ldp  x4, x5, [sp, #0x20]
        ldp  x2, x3, [sp, #0x10]
        ldp  x0, x1, [sp], #0x40
        b    #{CALL_BUILTIN:#x}
    chars:
        stp  x0, x1, [sp, #-0x60]!
        stp  x2, x3, [sp, #0x10]
        stp  x4, x5, [sp, #0x20]
        str  x30, [sp, #0x30]
        mov  x0, x5
        add  x1, sp, #0x40
        bl   #{body + e['char_hook']:#x}
        ldp  x4, x5, [sp, #0x20]
        ldr  x8, [x5]
        stp  x8, x0, [sp, #0x50]
        ldp  x2, x3, [sp, #0x10]
        ldp  x0, x1, [sp]
        add  x5, sp, #0x50
        bl   #{CALL_BUILTIN:#x}
        ldr  x30, [sp, #0x30]
        add  sp, sp, #0x60
        ret
    wiggle:
        stp  x0, x1, [sp, #-0x40]!
        stp  x2, x3, [sp, #0x10]
        stp  x4, x5, [sp, #0x20]
        str  x30, [sp, #0x30]
        ldur x8, [x29, #-0x18]
        ldr  x0, [x5]
        ldr  x1, [x8, #0x10]
        ldr  x2, [x8]
        bl   #{body + e['draw_hook']:#x}
        ldr  x30, [sp, #0x30]
        ldp  x4, x5, [sp, #0x20]
        ldp  x2, x3, [sp, #0x10]
        ldp  x0, x1, [sp], #0x40
        b    #{CALL_BUILTIN:#x}
    """
    stub = bytes(ks.asm(src, CAVE)[0])
    assert len(stub) == 72 * 4 <= 0x100 + 0x80, len(stub)
    assert body + len(fn) <= CAVE_END, "hook does not fit"
    return [(LINES, branch(LINES, CAVE)), (EMPTY, branch(EMPTY, CAVE + 24 * 4)),
            (TEXT, branch(TEXT, CAVE + 5 * 4)), (DRAW, branch(DRAW, CAVE + 11 * 4, link=True)),
            (NAME, branch(NAME, CAVE + 28 * 4, link=True)),
            *((a, branch(a, CAVE + 41 * 4, link=True)) for a in CHARS),
            (WIGGLE, branch(WIGGLE, CAVE + 58 * 4, link=True)),
            (GENDER, branch(GENDER, 0x2DF218)), (CAVE, stub), (body, fn),
            # cmp w12, #1: the first glyph sets the line height. All cells of every font are equally high, except our
            # Arabic ones, which hang lower
            *((a, struct.pack("<I", 0x7100059F)) for a in LINE_H)]


def ips():
    out = b"IPS32"
    for off, data in patches():
        out += struct.pack(">IH", off + 0x100, len(data)) + data                # NSO header is 0x100 bytes
    return out + b"EEOF"


def write(out):
    img = HERE.parent / "work/exefs/main.elfless.bin"
    if img.exists():
        b = img.read_bytes()
        for a, w in ORIG.items():
            assert struct.unpack_from("<I", b, a)[0] == w, f"unexpected instruction at {a:x}: not this game version"
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    p = out / f"{BUILD_ID}.ips"
    p.write_bytes(ips())
    print("wrote", p, p.stat().st_size)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--compile", action="store_true")
    ap.add_argument("--out", default="dist/iTzFaisal-Arabic/exefs")
    a = ap.parse_args()
    compile_hook() if a.compile else write(a.out)
