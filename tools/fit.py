#!/usr/bin/env python3
"""
Check translated batches: python -X utf8 -I tools/fit.py script/en/NNN.json [...]   (no argument = all)

Per id: present for every id of the batch, plain ASCII from the allowed set, the same codes as the Japanese
(\\1 \\2 \\3 \\4 \\i \\d $0-$7 R0-R3, any order), no stray backslash / $ / R+digit, length:
  msg: fits in at most 2 boxes (3 rows of 450 units, speaker label included) - 3 boxes = warning, more = error
  choice: at most 24 letters; word: at most 16 letters.
Exit code 1 if any error.
"""
import glob
import json
import os
import re
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import textfit  # noqa: E402
from game import ROOT  # noqa: E402

ALLOWED = set("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,'\"!?-:;()&/%+\\$")
CODES = re.compile(r"\\[1234id]|\$[0-7]|R[0-3]")
SPEAKERS = json.load(open(os.path.join(HERE, "speakers.json"), encoding="utf-8"))


def display(e, en):
    """The text as the build lays it out (speaker label + quotes for speeches)."""
    if e["op"] == 0x0A and e["speaker"]:
        return f'{SPEAKERS[e["speaker"]]}: "{en}"'
    return en


def check(ids, path):
    errs, warns = [], []
    d = json.load(open(path, encoding="utf-8"))
    batch = os.path.splitext(os.path.basename(path))[0]
    tsv = os.path.join(ROOT, "script", "batches", batch + ".tsv")
    want = [l.split("\t")[0] for l in open(tsv, encoding="utf-8").read().splitlines()[1:]
            if re.match(r"[ASBTP]\d{4,5}\t", l)] if os.path.exists(tsv) else []
    for i in want:
        if i not in d:
            errs.append(f"{i}: missing")
    for i, en in d.items():
        if i.startswith("_"):
            continue
        if i not in ids:
            errs.append(f"{i}: unknown id")
            continue
        if en is None:
            continue
        e = ids[i]
        bad = sorted(set(c for c in en if c not in ALLOWED))
        if bad:
            errs.append(f"{i}: characters not allowed: {''.join(bad)!r}")
        jc, ec = Counter(CODES.findall(e["speech"])), Counter(CODES.findall(en))
        if jc != ec:
            errs.append(f"{i}: codes differ: Japanese {sorted(jc.elements())} English {sorted(ec.elements())}")
        rest = CODES.sub("", en)
        if "\\" in rest or re.search(r"\$[0-7]", rest):
            errs.append(f"{i}: stray backslash or $digit")
        if "\n" in en:
            errs.append(f"{i}: no line breaks please")
        if e["op"] == 0x3D and len(en) > 24:
            errs.append(f"{i}: choice too long ({len(en)} > 24 letters)")
        elif e["op"] == 0x74 and len(en) > 16:
            errs.append(f"{i}: word too long ({len(en)} > 16 letters)")
        elif e["op"] == 0x0A:
            n = len(textfit.boxes(display(e, en)))
            if n > 3:
                errs.append(f"{i}: too long ({n} boxes); shorten")
            elif n == 3:
                warns.append(f"{i}: 3 boxes - shorten if you can")
    return errs, warns


def main(argv):
    ids = json.load(open(os.path.join(ROOT, "script", "ids.json"), encoding="utf-8"))
    paths = argv or sorted(glob.glob(os.path.join(ROOT, "script", "en", "[0-9]*.json")))
    bad = 0
    for p in paths:
        errs, warns = check(ids, p)
        for m in errs:
            print(f"{os.path.basename(p)} ERROR {m}")
        for m in warns:
            print(f"{os.path.basename(p)} warning {m}")
        print(f"{os.path.basename(p)}: {len(errs)} errors, {len(warns)} warnings")
        bad += len(errs)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
