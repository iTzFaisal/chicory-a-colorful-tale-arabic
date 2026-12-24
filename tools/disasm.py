"""Disassembler for the game's YYC executable: names GameMaker scripts/built-ins and annotates calls, strings, variables.

  uv run tools/disasm.py names REGEX            # function table entries (name -> address)
  uv run tools/disasm.py fn NAME|ADDR [N]       # annotated disassembly (N instructions max, default whole function)
  uv run tools/disasm.py xref NAME|ADDR|"str:text"   # code that references an address, calls it, or loads the string
"""
import re
import struct
import sys
from functools import cached_property
from pathlib import Path

import numpy as np
from capstone import CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN, Cs

ROOT = Path(__file__).resolve().parent.parent
IMG = ROOT / "work/exefs/main.elfless.bin"


class Image:
    def __init__(self, path=IMG):
        self.d = bytearray(path.read_bytes())
        d = self.d
        mod = struct.unpack_from("<I", d, 4)[0]
        assert d[mod:mod + 4] == b"MOD0"
        dyn = mod + struct.unpack_from("<i", d, mod + 4)[0]
        t = {}
        while True:
            k, v = struct.unpack_from("<QQ", d, dyn)
            if k == 0:
                break
            t.setdefault(k, v)
            dyn += 16
        self.dyn = t
        self.text_end = min(v for k, v in t.items() if k in (5, 6, 7) and v > 0x1000)
        self.syms, self.imports = {}, {}
        symtab, strtab = t[6], t[5]
        nsym = struct.unpack_from("<I", d, t[4] + 4)[0] if 4 in t else (strtab - symtab) // 24
        self.symname = []
        for i in range(nsym):
            n, info, _, shndx, val, _ = struct.unpack_from("<IBBHQQ", d, symtab + i * 24)
            nm = self.cstr(strtab + n)
            self.symname.append(nm)
            if shndx and val:
                self.syms.setdefault(val, nm)
        for tab, size in ((7, 8), (23, 2)):
            if tab in t:
                for o in range(t[tab], t[tab] + t[size], 24):
                    off, info, add = struct.unpack_from("<QQq", d, o)
                    ty, s = info & 0xFFFFFFFF, info >> 32
                    if ty == 1027:
                        struct.pack_into("<Q", d, off, add)
                    elif ty in (257, 1025, 1026):
                        val = struct.unpack_from("<Q", d, symtab + s * 24 + 8)[0]
                        if val:
                            struct.pack_into("<Q", d, off, val + add)
                        else:
                            self.imports[off] = self.symname[s]
        if 36 in t:
            base = 0
            for o in range(t[36], t[36] + t[35], 8):
                e = struct.unpack_from("<Q", d, o)[0]
                if not e & 1:
                    base = e + 8        # implicit addends are already image-relative
                else:
                    base += 63 * 8

    def cstr(self, a, n=200):
        e = self.d.find(b"\0", a, a + n)
        return self.d[a:e if e >= 0 else a + n].decode("utf-8", "replace")

    def text_like(self, a):
        s = self.d[a:a + 60].split(b"\0")[0]
        return len(s) > 1 and all(9 <= c < 127 or c > 0xC2 for c in s)

    @cached_property
    def funcs(self):
        """pointer pairs (name string, code address) anywhere in data"""
        q = np.frombuffer(bytes(self.d[:len(self.d) & ~7]), "<u8")
        te = self.text_end
        cand = np.nonzero((q[:-1] > te) & (q[:-1] < len(self.d)) & (q[1:] > 0x100) & (q[1:] < te) & (q[1:] % 4 == 0))[0]
        out = {}
        for i in cand:
            if i * 8 < te:
                continue
            a = int(q[i])
            if re.match(rb"[A-Za-z_@$][\w@$.]{2,}\0", self.d[a:a + 160]):
                out[self.cstr(a)] = int(q[i + 1])
        return out

    @cached_property
    def byaddr(self):
        r = dict(self.syms)
        for n, a in self.funcs.items():
            r[a] = n
        return r

    @cached_property
    def words(self):
        return np.frombuffer(bytes(self.d[:self.text_end & ~3]), "<u4")

    @cached_property
    def refs(self):
        """(addresses of adrp+add/ldr second instruction, target)"""
        w = self.words
        pc = np.arange(len(w), dtype=np.int64) * 4
        ad = np.nonzero((w & 0x9F000000) == 0x90000000)[0]
        imm = (((w[ad] >> 5) & 0x7FFFF) << 2 | (w[ad] >> 29) & 3).astype(np.int64)
        imm = np.where(imm & 0x100000, imm - 0x200000, imm)
        page = (pc[ad] & ~0xFFF) + (imm << 12)
        reg = w[ad] & 31
        src, tgt = [], []
        for k in range(1, 40):
            j = ad + k
            ok = j < len(w)
            x = w[np.minimum(j, len(w) - 1)]
            same = ok & (((x >> 5) & 31) == reg)
            add = same & ((x & 0xFFC00000) == 0x91000000)
            ldr = same & ((x & 0x3B000000) == 0x39000000)
            off = ((x >> 10) & 0xFFF).astype(np.int64)
            sh = np.where((x & 0x04800000) == 0x04800000, 4, (x >> 30)).astype(np.int64)
            for m, o in ((add, off), (ldr, off << sh)):
                src.append(pc[np.minimum(j, len(w) - 1)][m])
                tgt.append((page + o)[m])
        return np.concatenate(src), np.concatenate(tgt)

    @cached_property
    def calls(self):
        w = self.words
        i = np.nonzero((w & 0x7C000000) == 0x14000000)[0]
        o = (w[i] & 0x3FFFFFF).astype(np.int64)
        o = np.where(o & 0x2000000, o - 0x4000000, o)
        return i.astype(np.int64) * 4, (i + o) * 4

    def resolve(self, s):
        if s in self.funcs:
            return self.funcs[s]
        for a, n in self.syms.items():
            if n == s:
                return a
        return int(s, 16)

    @cached_property
    def starts(self):
        """function starts: call targets + table entries"""
        a = np.unique(np.concatenate([self.calls[1][(self.words[self.calls[0] // 4] >> 31) == 1], np.array(list(self.byaddr), np.int64)]))
        return a

    def func_of(self, a):
        i = np.searchsorted(self.starts, a, "right") - 1
        s = int(self.starts[i])
        return s, self.byaddr.get(s, f"sub_{s:x}")

    def plt(self, a):
        """import name behind a PLT stub"""
        w = struct.unpack_from("<4I", self.d, a)
        if (w[0] & 0x9F00001F) == 0x90000010 and (w[1] & 0xFFC003FF) == 0xF9400211:
            imm = ((w[0] >> 5) & 0x7FFFF) << 2 | (w[0] >> 29) & 3
            return self.imports.get((a & ~0xFFF) + (imm << 12) + ((w[1] >> 10) & 0xFFF) * 8)

    def note(self, t):
        if t in self.byaddr:
            return self.byaddr[t]
        if t < self.text_end:
            return self.plt(t) or f"sub_{t:x}"
        if self.text_like(t):
            return repr(self.cstr(t, 80))
        q = struct.unpack_from("<Q", self.d, t)[0] if t + 8 <= len(self.d) else 0
        if t in self.imports:
            return f"[{t:x}] import {self.imports[t]}"
        if q in self.byaddr:
            return f"[{t:x}] -> {self.byaddr[q]}"
        if self.text_end < q < len(self.d) and self.text_like(q):
            return f"[{t:x}] -> {self.cstr(q, 80)!r}"
        return f"[{t:x}] = {q:x}"

    def ptr(self, a):
        return struct.unpack_from("<Q", self.d, a)[0] if 0 < a <= len(self.d) - 8 else 0

    def describe(self, v):
        """what a known pointer value is: string, function, YYC built-in reference {name, id}, float constant"""
        if v in self.byaddr:
            return self.byaddr[v]
        if self.text_end < v < len(self.d):
            if self.text_like(v):
                return repr(self.cstr(v, 80))
            q = self.ptr(v)
            if self.text_end < q < len(self.d) and self.text_like(q):
                return f"&{self.cstr(q, 80)}"
            if q:
                f = struct.unpack("<d", struct.pack("<Q", q))[0]
                if 1e-4 < abs(f) < 1e7:
                    return f"{f:g}"
        return ""

    def dis(self, a, n=None):
        md = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
        reg, out = {}, []
        end = a + 4 * n if n else int(self.starts[np.searchsorted(self.starts, a, "right")])
        for i in md.disasm(bytes(self.d[a:end]), a):
            c, mn, ops = "", i.mnemonic, i.op_str
            first = ops.split(",")[0].strip()
            if mn == "adrp":
                reg[first] = int(ops.split("#")[1], 16)
            elif mn in ("bl", "b") and ops.startswith("#"):
                t = int(ops[1:], 16)
                c = self.note(t) if mn == "bl" or t in self.byaddr else ""
                if mn == "bl":
                    for r in range(19):
                        reg.pop(f"x{r}", None)
            elif mn == "blr":
                for r in range(19):
                    reg.pop(f"x{r}", None)
            else:
                m = re.match(r"(\w+), \[(x\d+)(?:, #(0x[0-9a-f]+|\d+))?\]$", ops)
                k = re.match(r"(x\d+), (x\d+), #(0x[0-9a-f]+|\d+)$", ops) if mn == "add" else None
                val = None
                if k and k[2] in reg:
                    val = reg[k[2]] + int(k[3], 0)
                    c = self.describe(val)
                elif m and m[2] in reg:
                    t = reg[m[2]] + int(m[3] or "0", 0)
                    if mn == "ldr" and m[1][0] == "x":
                        if t in self.imports:
                            c = "import " + self.imports[t]
                        else:
                            val = self.ptr(t) or None
                            c = (self.describe(val) or f"={val:x}") if val else f"[{t:x}]"
                    elif mn == "ldr" and m[1][0] == "d" and t + 8 <= len(self.d):
                        c = f"{struct.unpack_from('<d', self.d, t)[0]:g}"
                    else:
                        c = f"[{t:x}]"
                elif mn == "mov" and re.match(r"x\d+, x\d+$", ops):
                    val = reg.get(ops.split(", ")[1])
                if not mn.startswith(("str", "stp", "cmp", "cb", "tb", "b", "fcmp", "tst")):
                    reg.pop(first, None)
                    reg.pop("x" + first[1:], None)
                    if mn.startswith("ldp"):
                        reg.pop(ops.split(",")[1].strip(), None)
                    if val:
                        reg[first] = val
            out.append(f"{i.address:8x}  {mn:7} {ops:40}{'; ' + c if c else ''}")
        return out


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    im = Image()
    cmd, arg = sys.argv[1:3]
    if cmd == "names":
        for n, a in sorted(im.funcs.items()):
            if re.search(arg, n):
                print(f"{a:8x}  {n}")
    elif cmd == "fn":
        print("\n".join(im.dis(im.resolve(arg), int(sys.argv[3]) if len(sys.argv) > 3 else None)))
    elif cmd == "xref":
        if arg.startswith("str:"):
            b = arg[4:].encode() + b"\0"
            ts = [m.start() for m in re.finditer(re.escape(b), bytes(im.d)) if im.d[m.start() - 1] == 0]
        else:
            ts = [im.resolve(arg)]
        for t in ts:
            q = np.frombuffer(bytes(im.d[:len(im.d) & ~7]), "<u8")
            ptrs = [int(x) * 8 for x in np.nonzero(q == t)[0]]
            print(f"target {t:x}; pointers at {[hex(p) for p in ptrs]}")
            for tt in [t] + ptrs:
                s, g = im.refs
                for x in sorted(set(s[g == tt].tolist())):
                    print(f"  ref {x:x} in", "%x %s" % im.func_of(x))
            s, g = im.calls
            for x in s[g == t].tolist():
                print(f"  call {x:x} in", "%x %s" % im.func_of(x))


if __name__ == "__main__":
    main()
