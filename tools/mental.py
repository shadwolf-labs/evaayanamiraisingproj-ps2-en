#!/usr/bin/env python3
"""
Dump the mental-care menus (Rei asks what a word means; the player answers through a menu tree) as a readable
tree: script/mental_tree.txt. Each category CAT = {question, list}; list entry = {label (menu text),
text (sentence piece / Rei's reply template), child CAT}. Rei's reply = the chosen leaf's text with
%s0 = the word, %sN = the text of the entry chosen at menu level N-1 (%s1 = first menu), %sp = player surname.
Strings are shown as Pxxxx ids of script/program.json.

  python -X utf8 -I tools/mental.py
"""
import json
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from game import ROOT, local_path  # noqa: E402

B, F = 0x100000, 0x80


def main():
    e = open(local_path("SLPM_653.34"), "rb").read()
    w = lambda a: struct.unpack_from("<I", e, a - B + F)[0]
    prog = json.load(open(os.path.join(ROOT, "script", "program.json"), encoding="utf-8"))
    pid = {int(v["addr"], 16): k for k, v in prog.items()}
    syms = {}
    for l in open(os.path.join(ROOT, "out", "symbols.tsv"), encoding="utf-8"):
        a, sz, t, n = l.rstrip("\n").split("\t")[:4]
        syms[int(a, 16)] = (n, int(sz, 16))
    def s(a):
        if not a or not (B <= a < 0x264C00):
            return "-" if not a else f"#{a:x}"
        o = a - B + F
        t = e[o:e.index(b"\0", o)].decode("cp932", "replace").replace("\n", "|")
        return f"{pid.get(a, '?')} {t}"
    cats = {a: n for a, (n, sz) in syms.items() if n.startswith("Cat_") and sz == 8}
    children = set()
    for a in cats:
        lst = w(a + 4)
        n, sz = syms.get(lst, ("?", 0))
        for i in range(sz // 12):
            if w(lst + 12 * i + 8):
                children.add(w(lst + 12 * i + 8))
    out = []
    shared = {}          # Pid used as menu label AND sentence piece -> addresses of the piece pointers
    def walk(c, d):
        out.append("    " * d + f"[{cats.get(c, hex(c))}] Q: {s(w(c))}")
        lst = w(c + 4)
        n, sz = syms.get(lst, ("?", 0))
        for i in range(sz // 12):
            lab, txt, ch = (w(lst + 12 * i + 4 * k) for k in range(3))
            if lab and lab == txt and lab in pid:
                shared.setdefault(pid[lab], set()).add(lst + 12 * i + 4)
            out.append("    " * d + f"  - menu: {s(lab)}   text: {s(txt)}")
            if ch in cats:
                walk(ch, d + 2)
            elif ch:
                out.append("    " * d + f"    (child {ch:#x} not a category)")
    for c in sorted(cats):
        if c not in children:
            walk(c, 0)
            out.append("")
    for a, (n, sz) in sorted(syms.items()):
        if n.endswith("sp") and n.startswith("Cat_"):
            out.append(f"[{n}] special replies: " + " / ".join(s(w(a + 4 * k)) for k in range(sz // 4) if w(a + 4 * k) in pid))
    open(os.path.join(ROOT, "script", "mental_tree.txt"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    json.dump({k: sorted(f"{a:06x}" for a in v) for k, v in sorted(shared.items())},
              open(os.path.join(ROOT, "script", "mental_shared.json"), "w", encoding="utf-8"), indent=0)
    print(len(out), "lines")


if __name__ == "__main__":
    main()
