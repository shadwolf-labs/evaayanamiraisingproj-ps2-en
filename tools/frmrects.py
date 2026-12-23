"""List the picture rectangles (UV, in pixels of a 256-wide texture page) and screen positions a FRM uses.
  python -X utf8 tools/frmrects.py FILE ACS/PATH/x.frm"""
import os
import struct
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pics  # noqa: E402
import picedit  # noqa: E402


def frm_bytes(name, path):
    b = pics.find(name)
    parts = path.split("/")
    cur = b
    for p in parts[:-1]:
        cur = cur[picedit.locate(cur, [p, "__probe__"]) if False else 0:]
    return b


def rects(d):
    out = []
    p = 0
    while True:
        j = d.find(b"\x0b\x80\x04\x74", p)
        if j < 0:
            break
        uv = struct.unpack_from("<8f", d, j + 4)
        q = d.rfind(b"\x07\x80\x04\x6d", 0, j)
        xy = struct.unpack_from("<16h", d, q + 4)
        u0, v0, u1, v1 = uv[0] * 256, uv[1] * 256, uv[6] * 256, uv[7] * 256
        tex = d.rfind(b"\x06\x80\x01\x6c", 0, q)
        out.append((round(u0), round(v0), round(u1), round(v1), xy[0], xy[1], xy[12], xy[13], d[tex + 4:tex + 12].hex()))
        p = j + 4
    return out


def find_frm(b, want):
    if b[:4] == b"ACSF":
        for tag, name, c in pics.acs_entries(b):
            if name.lower() == want.lower():
                return c
            if c[:4] in (b"ACSF",):
                r = find_frm(c, want)
                if r:
                    return r
    elif b[:4] == b"64\0\0":
        for name, c in pics.dpf_members(b):
            r = find_frm(c, want)
            if r:
                return r
    return None


if __name__ == "__main__":
    d = find_frm(pics.find(sys.argv[1]), sys.argv[2])
    seen = set()
    for r in rects(d):
        if r[:4] not in seen:
            seen.add(r[:4])
            print(r)
