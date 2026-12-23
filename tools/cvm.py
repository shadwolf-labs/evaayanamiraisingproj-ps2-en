#!/usr/bin/env python3
"""
DATA.BIN = CRI CVM container ("CVMH", ROFSBLD Ver.1.43): a 0x1800-byte header, then a plain ISO9660 image
(2048-byte sectors, all 1,746 files in the root directory, no UDF).

Header fields we keep in step (big-endian):
  0x020 u32  size of the whole CVM file
  0x808 u32  size of the whole CVM file - 0x80C  ("ZONE" record)
  0x834 u32  size of the ISO part (= whole - 0x1800)
Everything else in the header is copied unchanged (the 'A' table at 0x1000 does not depend on file sizes).

  cvm.py list   DATA.BIN                       name, sector (in the ISO), size
  cvm.py get    DATA.BIN OUTDIR [NAME ...]     copy files out (no NAME = all)
  cvm.py build  DATA.BIN OUT.BIN [NAME=FILE ...]
       A replacement that fits in the file's sectors is written there (rest zero-filled); a bigger one goes
       after the end of the ISO and its old sectors are zero-filled. Directory record (both byte orders),
       ISO volume size and the header sizes are updated. No replacements = byte-identical copy.
"""
import os
import shutil
import struct
import sys

HDR = 0x1800
SECTOR = 2048


class Cvm:
    """A CVM in a file of its own (base 0) or inside a disc image (base = DATA.BIN's byte offset)."""
    def __init__(self, path, mode="rb", base=0, f=None):
        self.f = f or open(path, mode)
        self.base = base

    def read(self, sector, count=1):
        self.f.seek(self.base + HDR + sector * SECTOR)
        return bytearray(self.f.read(count * SECTOR))

    def write(self, sector, data):
        self.f.seek(self.base + HDR + sector * SECTOR)
        self.f.write(data)

    def files(self):
        """{NAME: (record sector, offset in that sector, lba, size)} for the root directory."""
        pvd = self.read(16)
        rlba, rsize = struct.unpack_from("<I", pvd, 158)[0], struct.unpack_from("<I", pvd, 166)[0]
        out = {}
        for s in range(rsize // SECTOR):
            d = self.read(rlba + s)
            pos = 0
            while pos < SECTOR and d[pos]:
                n = d[pos]
                nl = d[pos + 32]
                name = d[pos + 33:pos + 33 + nl].decode("latin-1")
                if name not in ("\0", "\1") and not d[pos + 25] & 2:
                    out[name.split(";")[0].upper()] = (rlba + s, pos, struct.unpack_from("<I", d, pos + 2)[0],
                                                       struct.unpack_from("<I", d, pos + 10)[0])
                pos += n
        return out

    def get(self, name, files=None):
        files = files or self.files()
        _, _, lba, size = files[name.upper()]
        return bytes(self.read(lba, (size + SECTOR - 1) // SECTOR)[:size])


def build(src, out, repl):
    shutil.copyfile(src, out)
    c = Cvm(out, "r+b")
    total = apply(c, repl)
    c.f.truncate(total)
    c.f.close()
    return total


def apply(c, repl, limit=None):
    """Write the replacements (NAME -> local file) into an open, writable CVM; return its new size in bytes.
    LIMIT = the most bytes the CVM may take (inside a disc image)."""
    files = c.files()
    pvd = c.read(16)
    end = struct.unpack_from("<I", pvd, 80)[0]          # ISO volume size in sectors
    for name, path in repl.items():
        rs, ro, lba, size = files[name.upper()]
        data = open(path, "rb").read()
        have = (size + SECTOR - 1) // SECTOR
        need = (len(data) + SECTOR - 1) // SECTOR
        padded = data + bytes(need * SECTOR - len(data))
        if need <= have:
            c.write(lba, padded + bytes((have - need) * SECTOR))
            new = lba
        else:
            c.write(lba, bytes(have * SECTOR))
            new = end
            c.write(new, padded)
            end += need
        rec = c.read(rs)
        struct.pack_into("<I", rec, ro + 2, new)
        struct.pack_into(">I", rec, ro + 6, new)
        struct.pack_into("<I", rec, ro + 10, len(data))
        struct.pack_into(">I", rec, ro + 14, len(data))
        c.write(rs, rec)
        files[name.upper()] = (rs, ro, new, len(data))
    struct.pack_into("<I", pvd, 80, end)
    struct.pack_into(">I", pvd, 84, end)
    c.write(16, pvd)
    total = HDR + end * SECTOR
    if limit is not None and total > limit:
        raise SystemExit(f"DATA.BIN would need {total:,} bytes, only {limit:,} available")
    for off, val in ((0x20, total), (0x808, total - 0x80C), (0x834, total - HDR)):
        c.f.seek(c.base + off)
        c.f.write(struct.pack(">I", val))
    return total


def main(argv):
    if len(argv) < 2:
        print(__doc__)
        return 2
    cmd, path = argv[0], argv[1]
    if cmd == "list":
        for name, (_, _, lba, size) in sorted(Cvm(path).files().items(), key=lambda x: x[1][2]):
            print(f"{lba}\t{size}\t{name}")
    elif cmd == "get":
        c = Cvm(path)
        files = c.files()
        os.makedirs(argv[2], exist_ok=True)
        for name in [n.upper() for n in argv[3:]] or sorted(files):
            open(os.path.join(argv[2], name), "wb").write(c.get(name, files))
    elif cmd == "build":
        repl = dict(a.split("=", 1) for a in argv[3:])
        print("built", argv[2], build(path, argv[2], repl), "bytes")
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
