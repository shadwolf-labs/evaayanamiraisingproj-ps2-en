#!/usr/bin/env python3
"""
Build the test disc test_j.iso from the original disc + our changed files.

  python -X utf8 -I tools/build.py [--test] [NAME=FILE ...]

  0. our steps write their results into work/build: scdtext.py (English scripts -> work/build/data/*.SCD;
     --test = placeholders for untranslated messages), elfpatch.py (program -> work/build/disc/SLPM_653.34).
     picedit.py (pictures with English lettering -> work/build/data/<FILE>, script/pictures.json).
     AYA_SKIP=text,elf,pics (comma list) leaves a step out (its old output in work/build is removed).
  1. the original disc is copied to test_j.iso (the original is only read)
  2. DATA.BIN is patched inside test_j.iso (tools/cvm.py apply): every file in work/build/data/ (named as in
     DATA.BIN, e.g. AYA.SCD) and NAME=FILE arguments. A file that grows goes after the end of the CVM, into
     the sectors of DUMMY2.DAT (50 MB of random filler right after DATA.BIN, read by nothing), which starts
     later and gets smaller by as much: no other file moves, the disc keeps its size.
  3. files outside DATA.BIN (work/build/disc/*, e.g. SLPM_653.34) are written in place (must fit their sectors).
ISO9660 and UDF records are both updated (tools/ps2/isopatch.py helpers).
"""
import os
import shutil
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "ps2"))
import cvm  # noqa: E402
import elfpatch  # noqa: E402
import scdtext  # noqa: E402
import picedit  # noqa: E402
import isopatch  # noqa: E402
from game import ORIGINAL, TEST, ROOT  # noqa: E402

BUILD = os.path.join(ROOT, "work", "build")
SECTOR = 2048


def main(argv):
    t0 = time.time()
    skip = set(os.environ.get("AYA_SKIP", "").split(","))
    test = "--test" in argv
    argv = [a for a in argv if a != "--test"]
    ddir, odir = os.path.join(BUILD, "data"), os.path.join(BUILD, "disc")
    if "text" in skip:
        for f in scdtext.FILES:
            if os.path.exists(os.path.join(ddir, f)):
                os.remove(os.path.join(ddir, f))
    else:
        for f, (d, x) in scdtext.build(ddir, test).items():
            print(f"{f}: {d} texts in English, {x} extra boxes")
    if "elf" in skip:
        if os.path.exists(os.path.join(odir, "SLPM_653.34")):
            os.remove(os.path.join(odir, "SLPM_653.34"))
    else:
        elfpatch.main([])
    if "pics" in skip:
        for f in picedit.table():
            if os.path.exists(os.path.join(ddir, f.upper())):
                os.remove(os.path.join(ddir, f.upper()))
    else:
        print(f"pictures: {picedit.build(ddir)} files with English lettering")
    repl = {}
    if os.path.isdir(ddir):
        for n in sorted(os.listdir(ddir)):
            repl[n.upper()] = os.path.join(ddir, n)
    for a in argv:
        n, p = a.split("=", 1)
        repl[n.upper()] = p
    shutil.copyfile(ORIGINAL, TEST)
    img = isopatch.Image(TEST)
    iso = img.iso_records()
    pstart, udf = img.udf()
    table = {k: (l, z) for l, z, k in isopatch._file_table(img, iso, udf)}
    dlba, dsize = table["/DATA.BIN"]
    plba, psize = table["/DUMMY2.DAT"]
    assert plba == dlba + (dsize + SECTOR - 1) // SECTOR, "DUMMY2.DAT no longer follows DATA.BIN"
    limit = (plba + psize // SECTOR - 1 - dlba) * SECTOR          # leave DUMMY2 one sector
    c = cvm.Cvm(None, base=dlba * SECTOR, f=img.f)
    total = cvm.apply(c, repl, limit)
    grow = (total + SECTOR - 1) // SECTOR - (dsize + SECTOR - 1) // SECTOR
    isopatch._set_place(img, iso, udf, pstart, "/DATA.BIN", dlba, total)
    if grow > 0:
        isopatch._set_place(img, iso, udf, pstart, "/DUMMY2.DAT", plba + grow, psize - grow * SECTOR)
    print(f"DATA.BIN: {len(repl)} files replaced ({', '.join(sorted(repl)) or '-'}), {total:,} bytes "
          f"(+{max(grow, 0)} sectors from DUMMY2.DAT)")
    if os.path.isdir(odir):
        for n in sorted(os.listdir(odir)):
            key = "/" + n.upper()
            lba, size = table[key]
            data = open(os.path.join(odir, n), "rb").read()
            have = (size + SECTOR - 1) // SECTOR
            if len(data) > have * SECTOR:
                raise SystemExit(f"{n}: {len(data):,} bytes do not fit its {have} sectors")
            img.write(lba, data + bytes(have * SECTOR - len(data)))
            isopatch._set_place(img, iso, udf, pstart, key, lba, len(data))
            print(f"{n}: replaced ({len(data):,} bytes)")
    img.f.close()
    print(f"{TEST}: {os.path.getsize(TEST):,} bytes ({time.time() - t0:.0f} s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
