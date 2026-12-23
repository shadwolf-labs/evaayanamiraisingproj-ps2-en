"""Pictures of Ayanami Ikusei Keikaku (PS2): TEX / ACS / DPF -> PNG and contact sheets.

  python -X utf8 tools/pics.py png NAME OUTDIR [--bright]   one file's pictures to PNG
        (exact stored colours; --bright = scaled for viewing, see brighten())
        NAME = a path, or a file name found in work/pics/raw, work/data, or inside KB/MM/SCD.DPF
        (e.g. KANA.ACS). ACS pictures are named FILE__sub.acs__tex.tex[_N].png
  python -X utf8 tools/pics.py sheets [DIR]        contact sheets of every TEX, ACS and DPF picture
        -> work/pics/sheets/sheet_NNN.jpg (+ index.txt: sheet -> labels)
  python -X utf8 tools/pics.py list NAME           show the chunk tree of a file

Formats (see NOTES.md "Pictures"):
  TEX  = TIM2 file. Header 0x80 bytes (format byte 1), u16 picture count at 6; u16 width, height at 8
         (whole picture, 0 = not given). Pictures are tiles of at most 256x256, stored column by column
         (top to bottom, then next column to the right). All pictures on this disc: 32-bit RGBA, linear,
         no CLUT, no mipmaps; alpha 0x80 = opaque.
  ACS  = "ACSF" container: u32 size, u32 count, u16 0x80 (header size); 0x1C-byte entries from 0x20:
         tag (4 bytes, reversed: "\0XET" = TEX), name[16], u32 offset (from this ACSF), u32 size.
         Tags: ACS (nested ACSF), TEX (TIM2), FRM (sprite frames), TXL (texture list), ANM (animation).
  DPF  = "64\0\0", u32 names end, u32 1, u32 count; 0x20-byte entries at 0x840: name[16],
         u32 offset/64, u32 size. Members are ACS files.
"""
import os
import struct
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "work", "pics", "raw")
DATA = os.path.join(ROOT, "work", "data")
SHEETS = os.path.join(ROOT, "work", "pics", "sheets")
DPFS = ["KB.DPF", "MM.DPF", "SCD.DPF"]


# ---------------------------------------------------------------- TIM2
def tim2_pictures(b):
    """-> list of (w, h, image_type, clut_type, rgba bytes or None)"""
    assert b[:4] == b"TIM2", b[:4]
    n = struct.unpack_from("<H", b, 6)[0]
    p = 0x80 if b[5] == 1 else 0x10
    out = []
    for _ in range(n):
        tot, csz, isz, hsz, ccol, pfmt, mips, ctype, itype, w, h = struct.unpack_from("<IIIHHBBBBHH", b, p)
        data = b[p + hsz:p + hsz + isz]
        clut = b[p + hsz + isz:p + hsz + isz + csz]
        out.append((w, h, itype, ctype, decode(data, clut, w, h, itype, ctype)))
        p += tot
    return out


def alpha(a):
    return min(255, a * 2)


def decode(data, clut, w, h, itype, ctype):
    """TIM2 image types: 1 = 16-bit, 2 = 24-bit, 3 = 32-bit, 4 = 4-bit, 5 = 8-bit.
    Only type 3 occurs on this disc (verified); the others are best-effort (linear, CSM1 CLUT)."""
    if itype == 3:
        px = bytearray(data[:w * h * 4])
        px[3::4] = bytes(alpha(a) for a in px[3::4])
        return bytes(px)
    if itype == 2:
        return Image.frombytes("RGB", (w, h), data[:w * h * 3]).convert("RGBA").tobytes()
    if itype == 1:
        out = bytearray()
        for (v,) in struct.iter_unpack("<H", data[:w * h * 2]):
            out += bytes(((v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3, 255 if v & 0x8000 else 0))
        return bytes(out)
    if itype in (4, 5):
        cols = []
        ent = 4 if (ctype & 0x3F) == 3 else 2
        for i in range(len(clut) // ent):
            if ent == 4:
                r, g, bb, a = clut[i * 4:i * 4 + 4]
                cols.append((r, g, bb, alpha(a)))
            else:
                v = struct.unpack_from("<H", clut, i * 2)[0]
                cols.append(((v & 31) << 3, ((v >> 5) & 31) << 3, ((v >> 10) & 31) << 3, 255 if v & 0x8000 else 0))
        if itype == 5 and len(cols) == 256 and not ctype & 0x80:  # CSM1: swap entries 8-15 / 16-23 per 32
            c2 = list(cols)
            for i in range(256):
                j = (i & ~0x18) | ((i & 8) << 1) | ((i & 16) >> 1)
                c2[i] = cols[j]
            cols = c2
        if itype == 5:
            idx = data[:w * h]
        else:
            idx = bytearray()
            for v in data[:(w * h + 1) // 2]:
                idx += bytes((v & 15, v >> 4))
        out = bytearray()
        for i in idx[:w * h]:
            out += bytes(cols[i] if i < len(cols) else (255, 0, 255, 255))
        return bytes(out)
    return None


def tiles_per_column(sizes, H=0):
    """The picture was cut into tiles of at most 256x256, column by column. Find k = tiles per column:
    every column has the same tile heights, all but the last tile of a column are 256 high, all but the
    last column are 256 wide. With H (from the header) the column height must equal H; without it the
    smallest k that fits is taken (only OPTION.ACS opt0 is ambiguous: its FRM puts tile 1 right of tile 0)."""
    n = len(sizes)
    for k in range(1, n + 1):
        if n % k:
            continue
        cols = [sizes[i:i + k] for i in range(0, n, k)]
        if len({tuple(h for w, h in c) for c in cols}) != 1:
            continue
        if any(len({w for w, h in c}) != 1 or any(h != 256 for w, h in c[:-1]) for c in cols):
            continue
        if any(c[0][0] != 256 for c in cols[:-1]):
            continue
        if H and sum(h for w, h in cols[0]) != H:
            continue
        return k
    return 0


def tim2_images(b):
    """Whole picture(s) of a TIM2 file: tiles stitched when they form one picture.
    -> list of (suffix, PIL image)"""
    pics = tim2_pictures(b)
    W, H = struct.unpack_from("<HH", b, 8)
    imgs = []
    for w, h, it, ct, px in pics:
        imgs.append(Image.frombytes("RGBA", (w, h), px) if px else Image.new("RGBA", (max(w, 1), max(h, 1)), (255, 0, 255, 255)))
    if len(imgs) == 1:
        return [("", imgs[0])]
    k = tiles_per_column([(im.width, im.height) for im in imgs], H)
    if not k:
        return [("_%d" % i, im) for i, im in enumerate(imgs)]  # layout not understood: keep the tiles
    pos, x, y = [], 0, 0
    for i, im in enumerate(imgs):
        pos.append((x, y))
        y += im.height
        if (i + 1) % k == 0:
            x, y = x + im.width, 0
    tw = max(px + im.width for (px, py), im in zip(pos, imgs))
    th = max(py + im.height for (px, py), im in zip(pos, imgs))
    if W and H and (tw, th) != (W, H):
        return [("_%d" % i, im) for i, im in enumerate(imgs)]
    sheet = Image.new("RGBA", (tw, th), (0, 0, 0, 0))
    for (px, py), im in zip(pos, imgs):
        sheet.paste(im, (px, py))
    return [("", sheet)]


# ---------------------------------------------------------------- ACS / DPF
def acs_entries(b):
    assert b[:4] == b"ACSF", b[:4]
    n = struct.unpack_from("<I", b, 8)[0]
    for i in range(n):
        e = 0x20 + i * 0x1C
        tag = b[e:e + 4][::-1].rstrip(b"\0").decode("latin1")
        name = b[e + 4:e + 20].split(b"\0")[0].decode("latin1")
        off, size = struct.unpack_from("<II", b, e + 20)
        yield tag, name, b[off:off + size]


def dpf_members(b):
    assert b[:4] == b"64\0\0", b[:4]
    n = struct.unpack_from("<I", b, 12)[0]
    for i in range(n):
        e = 0x840 + i * 0x20
        name = b[e:e + 16].split(b"\0")[0].decode("latin1")
        off, size = struct.unpack_from("<II", b, e + 16)
        yield name, b[off * 64:off * 64 + size]


def images(b, label):
    """All pictures in a file's bytes -> list of (label, PIL image)."""
    out = []
    if b[:4] == b"TIM2":
        for suf, im in tim2_images(b):
            out.append((label + suf, im))
    elif b[:4] == b"ACSF":
        for tag, name, c in acs_entries(b):
            if c[:4] in (b"TIM2", b"ACSF"):
                out += images(c, label + "__" + name)
    elif b[:4] == b"64\0\0":
        for name, c in dpf_members(b):
            out += images(c, label + "__" + name)
    return out


def tree(b, ind=""):
    if b[:4] == b"ACSF":
        for tag, name, c in acs_entries(b):
            extra = ""
            if c[:4] == b"TIM2":
                extra = " TIM2 %dx%d: " % struct.unpack_from("<HH", c, 8) + ", ".join(
                    "%dx%d t%d" % (w, h, it) for w, h, it, ct, px in tim2_pictures(c))
            print("%s%-4s %-16s %7d%s" % (ind, tag, name, len(c), extra))
            if c[:4] == b"ACSF":
                tree(c, ind + "  ")
    elif b[:4] == b"64\0\0":
        for name, c in dpf_members(b):
            print("%sDPF  %-16s %7d" % (ind, name, len(c)))
            tree(c, ind + "  ")
    elif b[:4] == b"TIM2":
        print("TIM2 %dx%d:" % struct.unpack_from("<HH", b, 8),
              ", ".join("%dx%d t%d" % (w, h, it) for w, h, it, ct, px in tim2_pictures(b)))


def find(name):
    if os.path.exists(name):
        return open(name, "rb").read()
    up = os.path.basename(name).upper()
    for d in (RAW, DATA):
        p = os.path.join(d, up)
        if os.path.exists(p):
            return open(p, "rb").read()
    for dpf in DPFS:
        p = os.path.join(DATA, dpf)
        if os.path.exists(p):
            for n, c in dpf_members(open(p, "rb").read()):
                if n.upper() == up:
                    return c
    sys.exit("not found: %s (extract it first: tools/cvm.py get work/disc/DATA.BIN work/pics/raw NAME)" % name)


def brighten(im):
    """Most art on this disc tops out at 185 (not 255) per channel; shown as stored it looks dark.
    185 * 0xB0 / 0x80 ~ 254 suggests the game draws it with a vertex colour above 0x80 (not verified in code).
    For viewing only: scale by 255/185 when the picture's maximum is <= 190."""
    rgb = im.convert("RGB")
    if max(hi for lo, hi in rgb.getextrema()) > 190:
        return im
    out = rgb.point(lambda v: min(255, v * 255 // 185)).convert("RGBA")
    out.putalpha(im.getchannel("A"))
    return out


def safe(s):
    return "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in s)


# ---------------------------------------------------------------- sheets
def all_files(d):
    fs = [os.path.join(d, f) for f in sorted(os.listdir(d)) if f.upper().endswith((".TEX", ".ACS"))]
    fs += [os.path.join(DATA, f) for f in DPFS if os.path.exists(os.path.join(DATA, f))]
    return fs


def font(size):
    for f in ("C:/Windows/Fonts/arial.ttf", "C:/Windows/Fonts/segoeui.ttf"):
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def sheets(d=RAW, per=40, cols=8, tw=320, th=240):
    os.makedirs(SHEETS, exist_ok=True)
    fnt = font(13)
    items = []
    for f in all_files(d):
        base = os.path.basename(f)
        for label, im in images(open(f, "rb").read(), base):
            items.append((label, im))
    rows = (per + cols - 1) // cols
    cellh = th + 34
    index = []
    for s in range(0, len(items), per):
        page = items[s:s + per]
        sh = Image.new("RGB", (cols * tw, rows * cellh), (40, 40, 40))
        dr = ImageDraw.Draw(sh)
        no = s // per
        for i, (label, im) in enumerate(page):
            x, y = (i % cols) * tw, (i // cols) * cellh
            bg = Image.new("RGBA", im.size, (96, 96, 96, 255))
            bg.alpha_composite(brighten(im))
            t = bg.convert("RGB")
            t.thumbnail((tw - 6, th - 4), Image.LANCZOS)
            sh.paste(t, (x + 3 + (tw - 6 - t.width) // 2, y + 2 + (th - 4 - t.height) // 2))
            txt = "%s %dx%d" % (label, im.width, im.height)
            # labels may be long: wrap at 40 chars
            for k in range(0, min(len(txt), 120), 44):
                dr.text((x + 4, y + th + 1 + (k // 44) * 15), txt[k:k + 44], fill=(255, 255, 160), font=fnt)
            index.append("sheet_%03d %s %dx%d" % (no, label, im.width, im.height))
        sh.save(os.path.join(SHEETS, "sheet_%03d.jpg" % no), quality=85)
    open(os.path.join(SHEETS, "index.txt"), "w", encoding="utf8").write("\n".join(index) + "\n")
    print(len(items), "pictures,", (len(items) + per - 1) // per, "sheets in", SHEETS)


def main(a):
    if len(a) >= 3 and a[0] == "png":
        bright = "--bright" in a
        a = [x for x in a if x != "--bright"]
        b = find(a[1])
        os.makedirs(a[2], exist_ok=True)
        base = os.path.basename(a[1]).upper()
        n = 0
        for label, im in images(b, base):
            p = os.path.join(a[2], safe(label) + ".png")
            (brighten(im) if bright else im).save(p)
            print(p, "%dx%d" % im.size)
            n += 1
        print(n, "pictures")
    elif a and a[0] == "sheets":
        sheets(a[1] if len(a) > 1 else RAW)
    elif len(a) >= 2 and a[0] == "list":
        tree(find(a[1]))
    else:
        print(__doc__)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
