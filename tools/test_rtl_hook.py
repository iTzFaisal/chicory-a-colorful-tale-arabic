"""Unit test of tools/rtl_hook.c: runs the compiled ARM64 code (rtl_hook.bin) in an emulator.

  uv run --with unicorn tools/test_rtl_hook.py
"""
import json
import struct
from pathlib import Path

from unicorn import UC_ARCH_ARM64, UC_HOOK_CODE, UC_MODE_ARM, Uc
from unicorn.arm64_const import UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_X2, UC_ARM64_REG_X30

from arabic_visual import shape

HERE = Path(__file__).resolve().parent
CODE, ENTRY = (HERE / "rtl_hook.bin").read_bytes(), json.loads((HERE / "rtl_hook.json").read_text())
BASE, DATA, STACK, RET, SET = 0x10000, 0x100000, 0x300000, 0x20000, 0x21000


def ar(s):
    return "".join(c for c, _ in shape(list(s)))


def machine():
    u = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
    for a, n in ((BASE, 0x2000), (RET, 0x2000), (DATA, 0x100000), (STACK, 0x20000)):
        u.mem_map(a, n)
    u.mem_write(BASE, CODE)
    u.reg_write(UC_ARM64_REG_SP, STACK + 0x1F000)
    u.reg_write(UC_ARM64_REG_X30, RET)
    return u


def lines(*ls):
    u = machine()
    for i, s in enumerate(ls):
        nxt = DATA + 0x100 * (i + 1) if i + 1 < len(ls) else 0
        u.mem_write(DATA + 0x100 * i, struct.pack("<QQ", nxt, DATA + 0x10000 + 0x1000 * i))
        u.mem_write(DATA + 0x10000 + 0x1000 * i, s.encode("utf-32-le") + b"\0" * 4)
    u.reg_write(UC_ARM64_REG_X0, DATA if ls else 0)
    u.emu_start(BASE + ENTRY["lines_hook"], RET)
    return [bytes(u.mem_read(DATA + 0x10000 + 0x1000 * i, 4 * len(s))).decode("utf-32-le") for i, s in enumerate(ls)]


def text(s):
    u = machine()
    u.mem_write(DATA + 0x1000, s.encode() + b"\0")
    u.mem_write(DATA + 0x100, struct.pack("<Qii", DATA + 0x1000, 1, len(s)))
    u.mem_write(DATA, struct.pack("<QiI", DATA + 0x100, 0, 1))
    u.mem_write(SET, struct.pack("<I", 0xD65F03C0))
    got = []

    def on(uc, addr, size, _):
        if addr == SET:
            assert uc.reg_read(UC_ARM64_REG_X0) == DATA
            got.append(bytes(uc.mem_read(uc.reg_read(UC_ARM64_REG_X1), 5000)).split(b"\0")[0].decode())
    u.hook_add(UC_HOOK_CODE, on)
    u.reg_write(UC_ARM64_REG_X0, DATA)
    u.reg_write(UC_ARM64_REG_X1, SET)
    u.emu_start(BASE + ENTRY["text_hook"], RET)
    return got[0] if got else s


def draw(x, s, centre):
    u = machine()
    u.mem_write(DATA + 0x1000, s.encode() + b"\0")
    u.mem_write(DATA + 0x100, struct.pack("<Qii", DATA + 0x1000, 1, len(s)))
    u.mem_write(DATA, struct.pack("<diI", x, 0, 0) + struct.pack("<QiI", DATA + 0x100, 0, 1) + struct.pack("<qiI", centre, 0, 10))
    for r, a in ((UC_ARM64_REG_X0, 0), (UC_ARM64_REG_X1, 16), (UC_ARM64_REG_X2, 32)):
        u.reg_write(r, DATA + a)
    u.emu_start(BASE + ENTRY["draw_hook"], RET)
    return struct.unpack("<d", bytes(u.mem_read(DATA, 8)))[0]


A, B = ar("مرحبا"), ar("شكرا")
rev = lambda s: s[::-1]  # noqa: E731
assert lines("Hello (1)") == ["Hello (1)"]
assert lines(A) == [rev(A)]
assert lines(f"{A} 123 {B}") == [f"{rev(B)} 123 {rev(A)}"]
assert lines(f"{A} Pizza!") == [f"!Pizza {rev(A)}"]
assert lines(f"{A} (Joy-Con R) {B}") == [f"{rev(B)} (Joy-Con R) {rev(A)}"]
assert lines(f"{A} 12/30, 50% {B}") == [f"{rev(B)} 50% ,12/30 {rev(A)}"]
assert lines(f"35 36 {A}") == [f"{rev(A)} 36 35"]
assert lines("abc", f"{B}؟", "12") == ["abc", f"؟{rev(B)}", "12"]
assert text("Hello") == "Hello"
assert text(f"{A} Pizza 42#{B} (7)") == f"{A} 24 azziP#{B} )7("
assert draw(90.0, A, 100) == 110.0 and draw(90.0, "abc", 100) == 90.0
print("rtl_hook ok")
