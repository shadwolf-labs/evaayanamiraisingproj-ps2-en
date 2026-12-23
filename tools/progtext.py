#!/usr/bin/env python3
"""
The program's own Japanese text (SLPM_653.34): items, dictionary words, mental-care lines, names, memory card ...

  python -X utf8 -I tools/progtext.py export     -> script/program.json + script/batches/P01.tsv ...
  (import is done by tools/elfpatch.py via pack())

Every string here is reached through pointers in data tables (never through code), so English may be longer:
all the strings' bytes (string + the zero padding after it) form one pool; pack() lays the English out in that
pool and rewrites every pointer. Strings in the pool that are not translated are copied as they are.
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from game import ROOT, local_path  # noqa: E402

B, F = 0x100000, 0x80
LO, HI = 0x24CB68, 0x258000          # the text area (found 2026-12-22)
SCAN = (0x200000, 0x264C00)          # where pointer tables live (.data/.rodata)
# extra room: KanjiFontTb (0x217DF0, 0x1C9E bytes), the kanji list of the name-entry kanji window, which
# tools/elfpatch.py switches off (English names need no kanji). Only valid together with that patch.
EXTRA = [(0x217DF0, 0x217DF0 + 0x1C9E)]


def load():
    return bytearray(open(local_path("SLPM_653.34"), "rb").read())


TEXT = (0x100000, 0x1ECA00)          # program code


def code_refs(elf, lo=LO, hi=HI):
    """Addresses in [lo, hi) that the code builds itself (lui + addiu/ori/load/store on the same register within
    a few instructions). Strings there must never move: code cannot be re-pointed by pack()."""
    out = set()
    lui = {}
    for a in range(TEXT[0], TEXT[1], 4):
        w = struct.unpack_from("<I", elf, a - B + F)[0]
        op, rs, rt, imm = w >> 26, (w >> 21) & 31, (w >> 16) & 31, w & 0xFFFF
        if op == 0x0F:                                   # lui rt, imm
            lui[rt] = (imm << 16, a)
            continue
        if op in (0x09, 0x0D) or 0x20 <= op <= 0x3F:    # addiu / ori / loads / stores
            if rs in lui and a - lui[rs][1] <= 64:
                v = lui[rs][0] + (imm if op == 0x0D else (imm - 0x10000 if imm & 0x8000 else imm))
                if lo <= v < hi:
                    out.add(v)
    return out


def refs_of(elf):
    refs = {}
    for a in range(SCAN[0], SCAN[1], 4):
        v = struct.unpack_from("<I", elf, a - B + F)[0]
        if LO <= v < HI:
            refs.setdefault(v, []).append(a)
    return refs


_syms = None


def symbols():
    """{addr: (size, name)} of the program's symbols in the text area (out/symbols.tsv, from the ELF)."""
    global _syms
    if _syms is None:
        _syms = {}
        for l in open(os.path.join(ROOT, "out", "symbols.tsv"), encoding="utf-8"):
            a, sz, t, n = l.rstrip("\n").split("\t")[:4]
            a = int(a, 16)
            if LO <= a < HI:
                _syms[a] = (int(sz, 16), n)
    return _syms


def strings(elf):
    """[(addr, bytes, slot_end, [pointer addrs])] for every pointed-to string in the text area.
    Only string literals the compiler made (symbols "@NNNN"); a slot ends at the next symbol (or the first
    non-zero byte). A literal that is also pointed into (not at its start) stays where it is."""
    refs = refs_of(elf)
    sy = symbols()
    starts = sorted(sy)
    nxt = {a: (starts[i + 1] if i + 1 < len(starts) else HI) for i, a in enumerate(starts)}
    inner = set()
    for v in refs:
        if v not in sy:
            inner.add(max((a for a in starts if a < v), default=None))
    out = []
    for a in sorted(refs):
        o = a - B + F
        if a not in sy or not sy[a][1].startswith("@") or a in inner:
            continue
        e = elf.index(b"\0", o)
        s = bytes(elf[o:e])
        if not s:
            continue
        try:
            s.decode("cp932")
        except UnicodeDecodeError:
            continue
        end = e
        lim = nxt[a] - B + F
        while end < lim and elf[end] == 0:
            end += 1
        out.append((a, s, end - F + B, refs[a]))
    return out


def group_of(ptr):
    for lo, hi, name in GROUPS:
        if lo <= ptr <= hi:
            return name
    return "misc"


GROUPS = [
    (0x215920, 0x216264, "table1"), (0x216980, 0x2169B0, "words-stats"), (0x217B04, 0x217DEC, "table3"),
    (0x219EE0, 0x21B0F4, "mental"), (0x21B350, 0x21C07C, "items"), (0x21C2A0, 0x21D124, "replies"),
    (0x24F998, 0x24FAA0, "memcard"), (0x264314, 0x264554, "table8"), (0x264894, 0x264B44, "table9"),
]


def export():
    elf = load()
    st = strings(elf)
    prog = {}
    for k, (a, s, end, r) in enumerate(st):
        t = s.decode("cp932")
        if all(c < 0x80 for c in s):
            continue                                  # file names etc.
        prog[f"P{k + 1:04d}"] = {"addr": f"{a:06x}", "room": end - a - 1, "jp": t,
                                 "group": group_of(r[0]), "refs": [f"{x:06x}" for x in r]}
    json.dump(prog, open(os.path.join(ROOT, "script", "program.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=0)
    # batches of ~250 lines, grouped
    rows = sorted(prog.items(), key=lambda kv: (kv[1]["group"], kv[0]))
    os.makedirs(os.path.join(ROOT, "script", "batches"), exist_ok=True)
    n = 0
    for i in range(0, len(rows), 260):
        n += 1
        with open(os.path.join(ROOT, "script", "batches", f"P{n:02d}.tsv"), "w", encoding="utf-8") as f:
            f.write("id\tgroup\troom\tjapanese\n")
            for k, e in rows[i:i + 260]:
                f.write(f"{k}\t{e['group']}\t{e['room']}\t{e['jp'].replace(chr(10), '|')}\n")
    print(f"{len(prog)} strings, {n} batches")


def pack(elf, english):
    """english: {Pid: text}. Rewrites the pool and pointers in elf (bytearray). Returns bytes used/free."""
    prog = json.load(open(os.path.join(ROOT, "script", "program.json"), encoding="utf-8"))
    st = strings(elf)
    by_addr = {int(e["addr"], 16): k for k, e in prog.items()}
    holes, items = [], []
    fixed = code_refs(elf)
    for a, s, end, r in st:
        k = by_addr.get(a)
        t = english.get(k) if k else None
        if any(a <= c < end for c in fixed):
            # the code itself points here (e.g. "selwin", the choice window's picture): stays as it is
            if t is not None:
                raise SystemExit(f"progtext: {k} at {a:06x} is used by code and cannot move")
            continue
        # '|' in the English = a new row (the Japanese has a newline there)
        data = t.replace("|", "\n").encode("cp932") if t is not None else s
        items.append((a, data + b"\0", r))
        holes.append([a, end])
    holes += [list(x) for x in EXTRA]
    for a, end in holes:
        elf[a - B + F:end - B + F] = bytes(end - a)
    # best fit (smallest hole that takes it), biggest strings first
    free = sorted(holes)
    newaddr = {}
    for a, data, r in sorted(items, key=lambda x: -len(x[1])):
        for h in sorted(free, key=lambda h: h[1] - h[0]):
            if h[1] - h[0] >= len(data):
                newaddr[a] = h[0]
                elf[h[0] - B + F:h[0] - B + F + len(data)] = data
                h[0] += len(data)
                break
        else:
            raise SystemExit(f"progtext: no room for {data[:40]!r} ({len(data)} bytes)")
    for a, data, r in items:
        for p in r:
            struct.pack_into("<I", elf, p - B + F, newaddr[a])
    # "Pxxxx+": a separate sentence-piece version of a mental-care menu label (script/mental_shared.json)
    shared = json.load(open(os.path.join(ROOT, "script", "mental_shared.json"), encoding="utf-8"))
    for k, t in english.items():
        if not k.endswith("+") or k[:-1] not in shared:
            continue
        data = t.replace("|", "\n").encode("cp932") + b"\0"
        for h in sorted(free, key=lambda h: h[1] - h[0]):
            if h[1] - h[0] >= len(data):
                at = h[0]
                elf[at - B + F:at - B + F + len(data)] = data
                h[0] += len(data)
                break
        else:
            raise SystemExit(f"progtext: no room for {k}")
        for p in shared[k[:-1]]:
            struct.pack_into("<I", elf, int(p, 16) - B + F, at)
    return sum(len(d) for _, d, _ in items), sum(h[1] - h[0] for h in free)


if __name__ == "__main__":
    if sys.argv[1:] == ["export"]:
        export()
