#!/usr/bin/env python3
"""
.SCD scripts (ASUKA.SCD, AYA.SCD, BATTLE.SCD, TITLE.SCD in DATA.BIN) - read and rebuild.

File: "SCR\\0", u32 label count, u32 code start (= 16 + 16 * count), u32 0, then label records
(char name[12], u32 offset into the code), then the code. Loaded whole by CScriptPlayer::LoadData
(0x1B53C0); labels found by name (GetLabelAddr 0x1B5520), addresses = code start + offset.

Code (CScriptPlayer::CommandProcess 0x1B6590): byte-aligned, little-endian. Each instruction is a u16
opcode followed by operands: v = u16 value, a = u32 code offset (jump/call target), s = u16 length n,
then n bytes (Shift-JIS text, zero byte included). OPS below lists each opcode's operands, read from
the decompiled interpreter (out/ghidra/fn/001b6590.c).

Text instructions: 0x0A message (shown in the text window, after EmbeddingString), others carry file
names or words (see TEXT_OPS).

  scd.py dis FILE.SCD [OUT.txt]       disassembly (checks that the whole file parses)
  scd.py check                        parse + rebuild all four scripts identically (work/data)
"""
import os
import struct
import sys

V, A, S = "v", "a", "s"
OPS = {
    0x00: "", 0x01: "ss", 0x02: "a", 0x03: "v", 0x04: "a", 0x05: "a", 0x06: "", 0x07: "vv", 0x08: "v", 0x09: "",
    0x0A: "s", 0x0B: "", 0x0C: "", 0x0D: "s", 0x0E: "s", 0x0F: "", 0x10: "", 0x11: "", 0x12: "vvv",
    0x13: "vvs", 0x14: "vv" + "s" * 10, 0x15: "v", 0x16: "", 0x17: "v", 0x18: "vv", 0x19: "vv", 0x1A: "",
    0x1B: "vv", 0x1C: "v", 0x1D: "v", 0x1E: "", 0x1F: "vv", 0x20: "", 0x21: "", 0x22: "vv", 0x23: "vs",
    0x24: "vs", 0x25: "", 0x26: "", 0x27: "v", 0x28: "", 0x29: "", 0x2A: "", 0x2B: "", 0x2C: "", 0x2D: "",
    0x2E: "", 0x2F: "", 0x30: "", 0x31: "v", 0x32: "", 0x33: "", 0x34: "", 0x35: "v", 0x36: "", 0x37: "",
    0x38: "", 0x39: "v", 0x3A: "", 0x3B: "vv", 0x3C: "", 0x3D: "vsa", 0x3E: "vv", 0x3F: "", 0x40: "va",
    0x41: "v", 0x42: "v", 0x43: "v", 0x44: "v", 0x45: "svv", 0x46: "", 0x47: "vv", 0x48: "vv", 0x49: "vvvv",
    0x4A: "vvvv", 0x4B: "vvva", 0x4C: "vvva", 0x4D: "v", 0x4E: "vvv", 0x4F: "vv", 0x50: "vv", 0x51: "vva",
    0x52: "vv", 0x53: "vv", 0x54: "vv", 0x55: "v", 0x56: "v", 0x57: "vv", 0x58: "vv", 0x59: "v", 0x5A: "vv",
    0x5B: "vv", 0x5C: "vv", 0x5D: "vv", 0x5E: "v", 0x5F: "va", 0x60: "va", 0x61: "vv", 0x62: "v", 0x63: "",
    0x64: "vvvv", 0x65: "", 0x66: "vv", 0x67: "svv", 0x68: "", 0x69: "v", 0x6A: "vva", 0x6B: "vv", 0x6C: "vv",
    0x6D: "", 0x6E: "vv", 0x6F: "", 0x70: "vvvvvvva", 0x71: "vvvvvvv", 0x72: "v", 0x73: "vvsa", 0x74: "vs",
    0x75: "v", 0x76: "v", 0x77: "v", 0x78: "v", 0x79: "vv", 0x7A: "v", 0x7B: "vv", 0x7C: "v", 0x7D: "",
    0x7E: "v", 0x7F: "", 0x80: "v", 0x81: "vv", 0x82: "vv", 0x83: "vv", 0x84: "vv", 0x85: "vv", 0x86: "v",
    0x87: "vsvvvvv", 0x88: "vv", 0x89: "vvv", 0x8A: "vvvv", 0x8B: "vvvvvv", 0x8C: "vvvv", 0x8D: "v", 0x8E: "vs",
    0x8F: "", 0x90: "v", 0x91: "s", 0x92: "v", 0x93: "vv", 0x94: "v", 0x95: "v", 0x96: "v", 0x97: "v", 0x98: "",
    0x99: "vvvvv", 0x9A: "vv",
}


class Ins:
    __slots__ = ("off", "op", "args")

    def __init__(self, off, op, args):
        self.off, self.op, self.args = off, op, args   # args: list of (kind, value); s value = bytes

    def encode(self, addr_map=None):
        out = bytearray(struct.pack("<H", self.op))
        for k, v in self.args:
            if k == V:
                out += struct.pack("<H", v)
            elif k == A:
                out += struct.pack("<I", addr_map[v] if addr_map is not None else v)
            else:
                out += struct.pack("<H", len(v)) + v
        return bytes(out)


class Script:
    def __init__(self, data):
        assert data[:4] == b"SCR\0", "not a SCR file"
        n, start, zero = struct.unpack_from("<III", data, 4)
        assert start == 16 + 16 * n and zero == 0
        self.labels = [(data[16 + i * 16:28 + i * 16], struct.unpack_from("<I", data, 28 + i * 16)[0])
                       for i in range(n)]
        self.code = data[start:]
        self.ins = []
        p, c = 0, self.code
        while p < len(c):
            op = struct.unpack_from("<H", c, p)[0]
            if op not in OPS:
                raise ValueError(f"unknown opcode {op:#x} at code offset {p:#x}")
            q, args = p + 2, []
            for k in OPS[op]:
                if k == V:
                    args.append((V, struct.unpack_from("<H", c, q)[0])); q += 2
                elif k == A:
                    args.append((A, struct.unpack_from("<I", c, q)[0])); q += 4
                else:
                    ln = struct.unpack_from("<H", c, q)[0]
                    args.append((S, bytes(c[q + 2:q + 2 + ln]))); q += 2 + ln
            if q > len(c):
                raise ValueError(f"instruction at {p:#x} runs past the end")
            self.ins.append(Ins(p, op, args))
            p = q
        starts = {i.off for i in self.ins}
        for name, off in self.labels:
            assert off in starts, f"label {name} -> {off:#x} not on an instruction"
        for i in self.ins:
            for k, v in i.args:
                if k == A:
                    assert v in starts, f"jump at {i.off:#x} -> {v:#x} not on an instruction"

    def build(self):
        """Lay the code out again (string lengths may have changed) and fix every address."""
        addr_map, p = {}, 0
        for i in self.ins:
            addr_map[i.off] = p
            p += len(i.encode(_zero_map))
        code = b"".join(i.encode(addr_map) for i in self.ins)
        n = len(self.labels)
        head = b"SCR\0" + struct.pack("<III", n, 16 + 16 * n, 0)
        head += b"".join(nm + struct.pack("<I", addr_map[off]) for nm, off in self.labels)
        return head + code


class _ZeroMap(dict):
    def __missing__(self, key):
        return 0


_zero_map = _ZeroMap()


def sjis(b):
    return b.rstrip(b"\0").decode("cp932", "backslashreplace")


def disasm(s):
    lab = {}
    for nm, off in s.labels:
        lab.setdefault(off, []).append(nm.rstrip(b"\0").decode("latin-1"))
    lines = []
    for i in s.ins:
        for nm in lab.get(i.off, []):
            lines.append(f"\n{nm}:")
        a = []
        for k, v in i.args:
            a.append(f"{v}" if k == V else f"@{v:x}" if k == A else repr(sjis(v)))
        lines.append(f"  {i.off:06x}  {i.op:02x}  " + ", ".join(a))
    return "\n".join(lines)


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILES = ["AYA.SCD", "ASUKA.SCD", "BATTLE.SCD", "TITLE.SCD"]


def main(argv):
    if argv and argv[0] == "dis":
        s = Script(open(argv[1], "rb").read())
        text = disasm(s)
        if len(argv) > 2:
            open(argv[2], "w", encoding="utf-8").write(text)
        else:
            print(text)
    elif argv and argv[0] == "check":
        for f in FILES:
            d = open(os.path.join(ROOT, "work", "data", f), "rb").read()
            s = Script(d)
            ops = {}
            for i in s.ins:
                ops[i.op] = ops.get(i.op, 0) + 1
            print(f, len(s.labels), "labels", len(s.ins), "instructions", "rebuild identical:", s.build() == d)
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
