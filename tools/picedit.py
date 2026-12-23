"""
English lettering for the game's pictures (script/pictures.json -> work/build/data/<FILE>).

pictures.json: {"FILE": [ {"pic": "stat.acs/m_stat.tex", "boxes": [[x0, y0, x1, y1, "English"], ...], options},
                          ... ], ...}
  FILE  a file in DATA.BIN (TEX, ACS or DPF); "pic" = the path of a TIM2 inside it (ACS entry / DPF member
        names joined by "/", "" for a TEX file). Coordinates are in the whole picture as `pics.py png` shows it
        (tiles stitched). A box may carry its own options as a 6th element (a dict).
  Options (per picture or per box):
    erase   "rows" (default): every row of the box is filled with its most common colour (flat or vertical
            gradient backgrounds: buttons, plates) - not counting the letters' colour, and (dark: true, the
            default) only among the row's darkest colours; "dark": false for dark letters on a light ground; "none": draw over what is there; "lerp": every row blends from the colour left of the box to the colour right of it; "col": every row takes the colour at column "col"; "clear": fill with "ground" (stored RGBA, alpha 0..128; default
            transparent) for letters on a sprite of their own; [x0, y0, x1, y1]: copy that
            clean patch over the box (tiled).
    rowink  true: letters coloured row by row like the old lettering (colour fades)
    color   text colour [r, g, b] or "auto" (the most common bright colour the old lettering used in the box)
    edge    [r, g, b, a] outline colour (none by default); edgew = outline width in pixels (1)
    font    Bahnschrift width: "Bold" / "Bold SemiCondensed" / "Bold Condensed" / "SemiBold ..." (the widest of
            the default list that fits is taken) or a .ttf path
    size    largest letter size in pixels (default: box height); align "c" / "l" / "r"; dy = shift down
  Pixels are stored 32-bit RGBA with alpha 0..128 (pics.py); the file keeps its size: only pixel bytes change.

  python -X utf8 tools/picedit.py preview [FILE ...]   -> work/pics/preview/*.png (old | new, 3x)
build.py calls build(ddir).
"""
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import pics  # noqa: E402

TABLE = os.path.join(ROOT, "script", "pictures.json")
PREVIEW = os.path.join(ROOT, "work", "pics", "preview")
FONT = "C:/Windows/Fonts/bahnschrift.ttf"
WIDTHS = ["Bold", "Bold SemiCondensed", "Bold Condensed"]
S = 4


# ------------------------------------------------------------------ locating pictures
def locate(b, path, base=0):
    """Absolute offset of the TIM2 named by path (list of names) inside file bytes b."""
    if not path:
        assert b[:4] == b"TIM2", b[:4]
        return base
    name = path[0].lower()
    if b[:4] == b"ACSF":
        n = struct.unpack_from("<I", b, 8)[0]
        for i in range(n):
            e = 0x20 + i * 0x1C
            nm = b[e + 4:e + 20].split(b"\0")[0].decode("latin1").lower()
            off, size = struct.unpack_from("<II", b, e + 20)
            if nm == name:
                return locate(b[off:off + size], path[1:], base + off)
    elif b[:4] == b"64\0\0":
        n = struct.unpack_from("<I", b, 12)[0]
        for i in range(n):
            e = 0x840 + i * 0x20
            nm = b[e:e + 16].split(b"\0")[0].decode("latin1").lower()
            off, size = struct.unpack_from("<II", b, e + 16)
            if nm == name:
                return locate(b[off * 64:off * 64 + size], path[1:], base + off * 64)
    raise KeyError("/".join(path))


def tiles(b, at):
    """TIM2 at offset at -> (list of (pixel offset, w, h, x, y), whole w, whole h)."""
    n = struct.unpack_from("<H", b, at + 6)[0]
    W, H = struct.unpack_from("<HH", b, at + 8)
    p = at + (0x80 if b[at + 5] == 1 else 0x10)
    t = []
    for _ in range(n):
        tot, csz, isz, hsz, ccol, pfmt, mips, ctype, itype, w, h = struct.unpack_from("<IIIHHBBBBHH", b, p)
        assert itype == 3, "only 32-bit pictures occur on this disc"
        t.append([p + hsz, w, h])
        p += tot
    if len(t) == 1:
        return [(o, w, h, 0, 0) for o, w, h in t], t[0][1], t[0][2]
    k = pics.tiles_per_column([(w, h) for o, w, h in t], H)
    assert k, "tile layout not understood"
    out, x, y = [], 0, 0
    for i, (o, w, h) in enumerate(t):
        out.append((o, w, h, x, y))
        y += h
        if (i + 1) % k == 0:
            x, y = x + w, 0
    return out, max(x + w for o, w, h, x, y in out), max(y + h for o, w, h, x, y in out)


def read(b, at):
    tl, W, H = tiles(b, at)
    a = np.zeros((H, W, 4), np.uint8)
    for o, w, h, x, y in tl:
        a[y:y + h, x:x + w] = np.frombuffer(b, np.uint8, w * h * 4, o).reshape(h, w, 4)
    return a, tl


def write(out, a, tl):
    for o, w, h, x, y in tl:
        out[o:o + w * h * 4] = np.ascontiguousarray(a[y:y + h, x:x + w]).tobytes()


# ------------------------------------------------------------------ lettering
def font(var, size):
    if var.endswith((".ttf", ".otf", ".ttc")):
        return ImageFont.truetype(var, size)
    f = ImageFont.truetype(FONT, size)
    f.set_variation_by_name(var)
    return f


def fit(text, w, h, widths):
    for size in range(h, 5, -1):
        for var in widths:
            f = font(var, size)
            x0, y0, x1, y1 = f.getbbox(text)
            if x1 - x0 <= w and y1 - y0 <= h:
                return f
    return font(widths[-1], 6)


def coverage(w, h, text, o):
    """Letter coverage 0..1 (h x w) for text centred in a w x h box."""
    # "sx" < 1: letters squeezed sideways (drawn wider, then narrowed), like Evangelion's title cards
    W, H = int(w * S / o.get("sx", 1)), h * S
    pad = o.get("pad", 1) * S
    size = o.get("size")
    widths = [o["font"]] if "font" in o and o["font"] not in WIDTHS else (
        WIDTHS[WIDTHS.index(o["font"]):] if "font" in o else WIDTHS)
    f = fit(text, W - 2 * pad, min(H, size * S) if size else H, widths)
    x0, y0, x1, y1 = f.getbbox(text)
    # vertical centre on the capital letters (descenders hang below), like the game's own lettering
    cx0, cy0, cx1, cy1 = f.getbbox("H")
    ox = {"c": (W - (x1 - x0)) // 2 - x0, "l": pad - x0, "r": W - pad - x1}[o.get("align", "c")]
    oy = (H - (cy1 - cy0)) // 2 - cy0 + int(o.get("dy", 0) * S)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).text((ox, oy), text, font=f, fill=255)
    return np.asarray(m.resize((w, h), Image.BOX), float) / 255


def grow(c, n):
    out = c.copy()
    for _ in range(n):
        g = out.copy()
        g[1:] = np.maximum(g[1:], out[:-1]); g[:-1] = np.maximum(g[:-1], out[1:])
        g[:, 1:] = np.maximum(g[:, 1:], out[:, :-1]); g[:, :-1] = np.maximum(g[:, :-1], out[:, 1:])
        out = g
    return out


def edit(a, box, opts):
    x0, y0, x1, y1, text = box[:5]
    o = dict(opts)
    if len(box) > 5:
        o.update(box[5])
    reg = a[y0:y1, x0:x1].astype(float)
    old = reg.copy()
    er = o.get("erase", "rows")
    col = o.get("color", "auto")
    if col == "auto":
        # the old lettering's colour: the most common bright colour in the box
        px = old.reshape(-1, 4)
        cand = px[px[:, :3].sum(1) > o.get("bright", 300)][:, :3]
        if len(cand):
            v, c = np.unique(cand.astype(int), axis=0, return_counts=True)
            col = v[c.argmax()].tolist()
        else:
            col = [255, 255, 255]
    if er == "rows":
        ink = np.array(col, float)
        for y in range(reg.shape[0]):
            row = a[y0 + y, x0:x1].reshape(-1, 4)
            far = np.abs(row[:, :3].astype(float) - ink).sum(1) > o.get("inkdist", 60)
            row = row[far] if far.any() else row
            if o.get("dark", True):      # light letters on a dark ground: the ground is the darkest colour
                lum = row[:, :3].astype(int).sum(1)
                row = row[lum <= lum.min() + 30]
            v, c = np.unique(row, axis=0, return_counts=True)
            reg[y] = v[c.argmax()]
    elif er == "lerp":
        # every row runs from the colour just left of the box to the colour just right of it
        k = o.get("lerpk", 2)
        L = a[y0:y1, max(0, x0 - k):x0].astype(float).mean(1)
        R = a[y0:y1, x1:x1 + k].astype(float).mean(1)
        t = np.linspace(0, 1, x1 - x0)[None, :, None]
        reg = L[:, None, :] * (1 - t) + R[:, None, :] * t
        if o.get("unline"):
            # a thin line running through the box (bright at both ends) is taken out: those rows get the
            # rows above and below them
            lum = reg[:, :, :3].sum(2).mean(1)
            bad = np.zeros(len(lum), bool)
            for y in range(len(lum)):
                nb = [lum[j] for j in (y - 2, y + 2) if 0 <= j < len(lum)]
                bad[y] = lum[y] - max(nb) > o["unline"]
            good = np.nonzero(~bad)[0]
            for y in np.nonzero(bad)[0]:
                up = good[good < y]; dn = good[good > y]
                src = [reg[up[-1]]] if len(up) else []
                src += [reg[dn[0]]] if len(dn) else []
                reg[y] = np.mean(src, 0)
    elif er == "vlerp":
        # every column runs from the colour just above the box to the colour just below it
        T = a[y0 - 1, x0:x1].astype(float)
        B = a[y1, x0:x1].astype(float)
        t = np.linspace(0, 1, y1 - y0)[:, None, None]
        reg = T[None] * (1 - t) + B[None] * t
    elif er == "col":
        # every row takes the colour of a clean column next to the box (plates shaded top to bottom)
        reg[:] = a[y0:y1, o["col"]].astype(float)[:, None, :]
    elif er == "clear":
        # transparent ground (lettering on its own sprite): stored RGBA with alpha 0..128
        reg[:] = np.array(o.get("ground", [33, 33, 33, 0]), float)
    elif er == "inpaint":
        # letter pixels (near the letters' colour, or "yellow": R+G well above 2B on a blue ground, when
        # yellow: true) and a 1-pixel halo are filled in from the surroundings, step by step. "border": a ring
        # of that many pixels around the box is used as known ground too (for boxes that are all letters/glow)
        bd = o.get("border", 0)
        H, W = a.shape[:2]
        py0, px0, py1, px1 = max(0, y0 - bd), max(0, x0 - bd), min(H, y1 + bd), min(W, x1 + bd)
        big = a[py0:py1, px0:px1].astype(float)
        ink = np.array(col, float)
        m = np.abs(big[:, :, :3] - ink).sum(2) < o.get("inkdist", 150)
        if o.get("yellow"):
            m |= (big[:, :, 0] + big[:, :, 1] - 2 * big[:, :, 2]) > o.get("yellow")
        if o.get("neutral"):       # grey letters on tinted art: bright pixels with little colour
            mx, mn = big[:, :, :3].max(2), big[:, :, :3].min(2)
            m = (mn > o["neutral"]) & (mx - mn <= o.get("tint", 16))
            if o.get("halo"):      # and their dark blue or red halo (blue and red apart by this much)
                m |= np.abs(big[:, :, 2] - big[:, :, 0]) > o["halo"]
        if o.get("shadow"):        # the letters' dark shadow: pixels darker than this (R+G+B)
            m |= big[:, :, :3].sum(2) < o["shadow"]
        m = grow(m.astype(float), o.get("grow", 1)) > 0
        inner = np.zeros(m.shape, bool)
        inner[y0 - py0:y1 - py0, x0 - px0:x1 - px0] = True
        m &= inner
        known = ~m
        img = big.copy()
        for _ in range(400):
            if known.all():
                break
            acc = np.zeros_like(img); n = np.zeros(m.shape)
            for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                si = np.roll(img, (dy, dx), (0, 1)); sk = np.roll(known, (dy, dx), (0, 1))
                if dy == 1: sk[0] = False
                if dy == -1: sk[-1] = False
                if dx == 1: sk[:, 0] = False
                if dx == -1: sk[:, -1] = False
                acc += si * sk[:, :, None]; n += sk
            upd = ~known & (n > 0)
            img[upd] = acc[upd] / n[upd][:, None]
            known |= upd
        reg = img[y0 - py0:y1 - py0, x0 - px0:x1 - px0]
    elif isinstance(er, list):
        ex0, ey0, ex1, ey1 = er
        patch = a[ey0:ey1, ex0:ex1].astype(float)
        ph, pw = patch.shape[:2]
        reg = patch[np.arange(y1 - y0)[:, None] % ph, np.arange(x1 - x0)[None, :] % pw]
        if o.get("match", True):
            # same brightness as the ground around the box: per row, the patch is shifted to run from the
            # colour just left of the box to the colour just right of it
            k = 3
            L = a[y0:y1, max(0, x0 - k):x0, :3].astype(float).mean(1)
            R = a[y0:y1, x1:x1 + k, :3].astype(float).mean(1)
            t = np.linspace(0, 1, x1 - x0)[None, :, None]
            target = L[:, None, :] * (1 - t) + R[:, None, :] * t
            # keep the patch's grain (its difference from its own smoothed shading), take the shading
            # from the surroundings
            w = 9
            pad = np.pad(reg[:, :, :3], ((0, 0), (w, w), (0, 0)), mode="edge")
            cs = np.cumsum(pad, 1)
            smooth = (cs[:, 2 * w:] - np.concatenate([np.zeros_like(cs[:, :1]), cs[:, :-2 * w - 1]], 1)) / (2 * w + 1)
            reg[:, :, :3] += target - smooth[:, :reg.shape[1]]
    if o.get("rowink"):
        # letters coloured row by row like the old ones (vertical colour fade): per row the old pixel that
        # differs most from the erased ground; rows without old letters take the nearest row's colour
        d = np.abs(old[:, :, :3] - reg[:, :, :3]).sum(2)
        rows = [None] * d.shape[0]
        for y in range(d.shape[0]):
            if d[y].max() > o.get("rowinkmin", 150):
                rows[y] = old[y, d[y].argmax(), :3]
        have = [y for y in range(len(rows)) if rows[y] is not None]
        if have:
            col = np.array([rows[min(have, key=lambda h: abs(h - y))] for y in range(len(rows))], float)
            col = col[:, None, :]
    if text:
        cov = coverage(x1 - x0, y1 - y0, text, o)
        if o.get("edge"):
            e = grow(cov, o.get("edgew", 1))
            ea = e * o["edge"][3] / 255
            reg[:, :, :3] = reg[:, :, :3] * (1 - ea[:, :, None]) + np.array(o["edge"][:3]) * ea[:, :, None]
            reg[:, :, 3] = np.maximum(reg[:, :, 3], e * 128)
        reg[:, :, :3] = reg[:, :, :3] * (1 - cov[:, :, None]) + np.asarray(col, float) * cov[:, :, None]
        reg[:, :, 3] = np.maximum(reg[:, :, 3], cov * 128)
    a[y0:y1, x0:x1] = np.clip(np.rint(reg), 0, 255).astype(np.uint8)


# ------------------------------------------------------------------ files
def table():
    return json.load(open(TABLE, encoding="utf-8")) if os.path.exists(TABLE) else {}


def make(name, specs):
    """-> (new file bytes, [(label, old RGBA array, new RGBA array)])."""
    b = pics.find(name)
    out = bytearray(b)
    shots = []
    for spec in specs:
        path = [p for p in spec.get("pic", "").split("/") if p]
        at = locate(b, path)
        a, tl = read(bytes(out), at)          # earlier specs' edits of the same picture stay
        before = read(b, at)[0]
        opts = {k: v for k, v in spec.items() if k not in ("pic", "boxes", "logo")}
        if "logo" in spec:                    # English title logo (tools/logo.py) at x, y
            import logo
            x, y = spec["logo"]
            if (x, y) == (0, 0) and a.shape[:2] == (192, 368):
                a[:] = logo.make()
            else:
                logo.blend_into(a, (x, y))
        for box in spec["boxes"]:
            edit(a, box, opts)
        write(out, a, tl)
        shots.append((name + "__" + "_".join(path), before, a))
    assert len(out) == len(b)
    return bytes(out), shots


def build(ddir, only=None):
    os.makedirs(ddir, exist_ok=True)
    n = 0
    for name, specs in table().items():
        if only and name.upper() not in only:
            continue
        data, _ = make(name, specs)
        open(os.path.join(ddir, name.upper()), "wb").write(data)
        n += 1
    return n


def view(a):
    im = Image.fromarray(a.copy())
    px = np.asarray(im).copy()
    px[:, :, 3] = np.minimum(255, px[:, :, 3].astype(int) * 2)
    bg = Image.new("RGBA", im.size, (40, 40, 60, 255))
    bg.alpha_composite(Image.fromarray(px))
    return bg


def preview(names):
    os.makedirs(PREVIEW, exist_ok=True)
    for name, specs in table().items():
        if names and name.upper() not in names:
            continue
        _, shots = make(name, specs)
        for label, old, new in shots:
            o, n = view(old), view(new)
            sheet = Image.new("RGBA", (o.width * 2 + 8, o.height), (255, 0, 255, 255))
            sheet.paste(o, (0, 0))
            sheet.paste(n, (o.width + 8, 0))
            sheet = sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST)
            p = os.path.join(PREVIEW, pics.safe(label) + ".png")
            sheet.save(p)
            print(p)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "preview":
        preview([x.upper() for x in a[1:]])
    else:
        print(__doc__)
