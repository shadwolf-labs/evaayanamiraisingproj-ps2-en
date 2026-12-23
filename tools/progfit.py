#!/usr/bin/env python3
"""
Program text: batches and checker.

  python -X utf8 -I tools/progfit.py batches            -> script/batches/P1.tsv (items, names, stats),
                                                          P2.tsv (mental care), P3.tsv (Rei's talk + memory card)
  python -X utf8 -I tools/progfit.py check [P1 ...]     checks script/en/P1.json ...

Rules per string (column "rule" of the batch):
  name    one row, at most 200 units (item names, dictionary words, stats)
  desc    at most 3 rows ('|' separates rows), each at most 312 units (item descriptions)
  menu    one row, at most 200 units (mental-care menu entries)
  piece   sentence piece used inside a mental-care sentence: one row, short
  msg     message window: wraps by itself, at most 3 rows of 450 (%s0 counted as a long word)
  card    memory-card message: wraps by itself; '|' = forced new row; at most 2.2x the Japanese letters
Codes %s0-%s6 and %sp must stay (msg/card: the same set as the Japanese; mental-care sentences: any).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import textfit  # noqa: E402
from game import ROOT  # noqa: E402

ALLOWED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,'\"!?-:;()&/%+|")
CODE = re.compile(r"%s[0-6p]")
FILES = {"P1": ("items", "words-stats", "table3"), "P2": ("mental", "table9"), "P3": ("replies", "memcard")}


def prog():
    return json.load(open(os.path.join(ROOT, "script", "program.json"), encoding="utf-8"))


def mental_roles():
    """Pxxxx -> 'menu' / 'piece' / 'tmpl' / 'q' from script/mental_tree.txt."""
    roles = {}
    for l in open(os.path.join(ROOT, "script", "mental_tree.txt"), encoding="utf-8"):
        m = re.search(r"Q: (P\d+)", l)
        if m:
            roles.setdefault(m.group(1), "msg")
        m = re.search(r"menu: (P\d+|-) .*text: (P\d+|-)", l)
        if m:
            a, b = m.groups()
            if a != "-":
                roles[a] = "menu"
            if b != "-" and b != a:
                roles.setdefault(b, "msg" if a == "-" else "piece")
            elif b != "-":
                roles[b] = "menu"
    return roles


def rule(k, e, roles):
    g, jp = e["group"], e["jp"]
    if g in ("items",):
        return "desc" if "\n" in jp or len(jp) > 9 else "name"
    if g in ("words-stats", "table3"):
        return "name"
    if g in ("mental", "table9"):
        return roles.get(k, "msg")
    if g == "memcard":
        return "card"
    return "msg"


def batches():
    p, roles = prog(), mental_roles()
    for f, groups in FILES.items():
        with open(os.path.join(ROOT, "script", "batches", f + ".tsv"), "w", encoding="utf-8") as o:
            o.write("id\tgroup\trule\tjapanese ('|' = new row)\n")
            for k, e in p.items():
                if e["group"] in groups:
                    o.write(f"{k}\t{e['group']}\t{rule(k, e, roles)}\t{e['jp'].replace(chr(10), '|')}\n")
        print(f, sum(1 for e in p.values() if e["group"] in groups))


def check(f):
    p, roles = prog(), mental_roles()
    d = json.load(open(os.path.join(ROOT, "script", "en", f + ".json"), encoding="utf-8"))
    errs = []
    for k, e in p.items():
        if e["group"] in FILES[f] and k not in d:
            errs.append(f"{k}: missing")
    for k, en in d.items():
        if k.startswith("_") or en is None:
            continue
        plus = k.endswith("+")
        if k.rstrip("+") not in p:
            errs.append(f"{k}: unknown id")
            continue
        e = p[k.rstrip("+")]
        r = "piece" if plus else rule(k, e, roles)
        bad = sorted(set(c for c in en if c not in ALLOWED))
        if bad:
            errs.append(f"{k}: characters not allowed: {''.join(bad)!r}")
        if "%" in CODE.sub("", en):
            errs.append(f"{k}: stray %")
        jc, ec = sorted(CODE.findall(e["jp"])), sorted(CODE.findall(en))
        if r in ("msg", "card") and jc != ec and not (e["group"] in ("mental", "table9")):
            errs.append(f"{k}: codes differ: Japanese {jc} English {ec}")
        rows = en.split("|")
        w = [textfit.width(x.replace("%s0", "$0").replace("%sp", "\\1")) for x in rows]
        if r in ("name", "menu") and (len(rows) > 1 or w[0] > 200):
            errs.append(f"{k}: {r}: one row of at most 200 units (now {len(rows)} rows, {max(w)})")
        if r == "piece" and (len(rows) > 1 or w[0] > 200):
            errs.append(f"{k}: piece: too long ({max(w)} > 200)")
        if r == "desc" and (len(rows) > 3 or max(w) > 312):
            errs.append(f"{k}: desc: at most 3 rows of 312 units (now {len(rows)} rows, widest {max(w)})")
        if r == "msg":
            n = len(textfit.wrap(" ".join(rows).replace("%s0", "$0").replace("%sp", "\\1")))
            if n > 3:
                errs.append(f"{k}: msg: {n} rows > 3")
        if r == "card" and len(en) > 2.2 * len(e["jp"]) + 10:
            errs.append(f"{k}: card: too long ({len(en)} letters, Japanese {len(e['jp'])})")
    return errs


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["batches"]:
        batches()
    elif a[:1] == ["check"]:
        bad = 0
        for f in a[1:] or list(FILES):
            if not os.path.exists(os.path.join(ROOT, "script", "en", f + ".json")):
                continue
            errs = check(f)
            for m in errs:
                print(f"{f} ERROR {m}")
            print(f"{f}: {len(errs)} errors")
            bad += len(errs)
        sys.exit(1 if bad else 0)
