#!/usr/bin/env python3
"""
Save states keep the whole script (AYA/ASUKA/BATTLE.SCD) in memory from boot, so choice windows moved by
scdtext.fit_choices only show after a fresh boot. This prints run.py poke steps that write the new window
positions (op 0x3B x) from work/build/data into a memory dump of the state.

  python -X utf8 -I tools/run.py OUT load:SLOT wait:3 dump:m --image test_j.iso
  python -X utf8 -I tools/choicepokes.py OUT/m.ee > pokes.txt
  python -X utf8 -I tools/run.py OUT load:SLOT wait:3 $(cat pokes.txt) save:NEW --image test_j.iso
"""
import os
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "work", "build", "data")


def main(dump):
    orig = open(dump, "rb").read()
    m = bytearray(orig)
    for f in ("AYA.SCD", "ASUKA.SCD", "BATTLE.SCD"):
        n = open(os.path.join(DATA, f), "rb").read()
        i = 0
        while True:
            i = n.find(b"\x3b\x00", i + 1)
            if i < 0:
                break
            if n[i + 6:i + 8] != b"\x3d\x00":
                continue
            ctx, x = n[i + 4:i + 40], n[i + 2:i + 4]      # y + the first choice text find the copy in memory
            j = -1
            while True:
                j = orig.find(ctx, j + 1)
                if j < 0:
                    break
                m[j - 2:j] = x
    words = sorted({k & ~3 for k in range(len(m)) if m[k] != orig[k]})
    print(" ".join("poke:%x:%08x" % (w, struct.unpack_from("<I", m, w)[0]) for w in words))


if __name__ == "__main__":
    main(sys.argv[1])
