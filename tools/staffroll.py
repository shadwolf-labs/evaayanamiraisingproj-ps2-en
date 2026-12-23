r"""Staff roll pages STAFF00-21.TEX: finds the Japanese text lines (grey letters) and turns script/staff.json
(English per page, one entry per line found: [role, name]) into script/pictures.json entries.

  python -X utf8 tools/staffroll.py lines [PAGE ...]   lines found (y0, y1, [x ranges]), role/name split
  python -X utf8 tools/staffroll.py make               writes the STAFFxx.TEX entries into script/pictures.json
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import picedit  # noqa: E402
import pics  # noqa: E402
from game import ROOT  # noqa: E402

STAFF = os.path.join(ROOT, "script", "staff.json")
NEUTRAL, TINT = 100, 16
FONT = "C:/Windows/Fonts/times.ttf"


def mask(a):
    c = a[:, :, :3].astype(int)
    mx, mn = c.max(2), c.min(2)
    m = (mn > NEUTRAL) & (mx - mn <= TINT)
    # picture panels (columns that are mostly not black) are not text; one column either side too
    panel = (c.sum(2) > 150).mean(0) > 0.5
    panel = panel | np.roll(panel, 1) | np.roll(panel, -1)
    m[:, panel] = False
    return m


def groups(cols, gap=14):
    out, s, pv = [], cols[0], cols[0]
    for x in cols[1:]:
        if x > pv + gap:
            out.append([int(s), int(pv)])
            s = x
        pv = x
    out.append([int(s), int(pv)])
    return out


def lines(a):
    m = mask(a)
    rows = m.sum(1) > 0
    out, y = [], 0
    while y < len(rows):
        if rows[y]:
            y0 = y
            while y < len(rows) and rows[y:y + 3].any():
                y += 1
            seg = m[y0:y]
            out.append([y0, y - 1, groups(np.nonzero(seg.sum(0))[0])])
        y += 1
    return [l for l in out if l[1] - l[0] >= 6]     # drop specks


def split(ls):
    """-> [(y0, y1, role [x0,x1] or None, name [x0,x1] or None)]: the name column is where most lines' last
    group starts; groups left of it are the role."""
    starts = [l[2][-1][0] for l in ls]
    col = max(set(starts), key=lambda s: sum(abs(t - s) <= 3 for t in starts)) if starts else 0
    out = []
    for y0, y1, gs in ls:
        role = [g for g in gs if g[1] < col - 4]
        name = [g for g in gs if g[1] >= col - 4]
        out.append((y0, y1, [role[0][0], role[-1][1]] if role else None,
                    [name[0][0], name[-1][1]] if name else None))
    return col, out


def page(i):
    b = pics.find("STAFF%02d.TEX" % i)
    a, _ = picedit.read(b, 0)
    return a


def panels(a):
    c = a[:, :, :3].astype(int)
    return np.nonzero((c.sum(2) > 150).mean(0) > 0.5)[0]


ROLE_C, NAME_C = [176, 170, 170], [188, 188, 190]


def entry(e):
    """-> (role, name, options) from a staff.json line entry."""
    if isinstance(e, dict):
        return e.get("r", ""), e.get("n", e.get("c", "")), e
    return e[0], e[1], {}


def make():
    staff = json.load(open(STAFF, encoding="utf-8"))
    t = picedit.table()
    for k in [k for k in t if k.startswith("STAFF")]:
        del t[k]
    bad = 0
    for pg, en in staff.items():
        if pg.startswith("_"):
            continue
        i = int(pg)
        a = page(i)
        erase, draw = [], []
        if isinstance(en, dict) and "manual" in en:
            erase = [r + [""] for r in en["erase"]]
            for x0, y0, x1, y1, txt, al in en["manual"]:
                draw.append([x0, y0, x1, y1, txt, {"align": al, "color": ROLE_C if al == "r" else NAME_C}])
        else:
            col, ls = split(lines(a))
            pc = panels(a)
            if len(ls) != len(en):
                print(f"STAFF{i:02d}: {len(ls)} lines found, {len(en)} given - not done")
                bad += 1
                continue
            for (y0, y1, role, name), e in zip(ls, en):
                r_en, n_en, o = entry(e)
                if "c" in o:                                   # a heading, centred where the old one was
                    g = name or role
                    erase.append([g[0] - 2, y0 - 2, g[1] + 3, y1 + 3, ""])
                    cx = (g[0] + g[1]) // 2
                    draw.append([cx - 250, y0 - 1, cx + 250, y1 + 2, o["c"], {"align": "c", "color": NAME_C}])
                    continue
                if role and r_en is not None:
                    erase.append([role[0] - 6, y0 - 4, role[1] + 6, y1 + 5, ""])
                if name and n_en is not None:
                    erase.append([name[0] - 6, y0 - 4, name[1] + 6, y1 + 5, ""])
                if r_en:
                    if "rbox" in o:
                        x0, ry0, x1, ry1, al = o["rbox"]
                        draw.append([x0, ry0, x1, ry1, r_en, {"align": al, "color": ROLE_C}])
                    else:
                        x1 = (role[1] if role else col - 20) + 1
                        left = [p for p in pc if p < x1 - 4]
                        x0 = (left[-1] + 5) if len(left) else 20
                        draw.append([x0, y0 - 1, x1, y1 + 2, r_en, {"align": "r", "color": ROLE_C}])
                if n_en:
                    x0 = name[0] if name else col
                    right = [p for p in pc if p > x0 + 4]
                    x1 = (right[0] - 4) if len(right) and not o.get("over") else 620
                    draw.append([x0, y0 - 1, x1, y1 + 2, n_en, {"align": "l", "color": NAME_C}])
        extra = en.get("extra", []) if isinstance(en, dict) else []
        if not isinstance(en, dict):
            extra = staff.get("_extra", {}).get(pg, [])
        t["STAFF%02d.TEX" % i] = [
            {"pic": "", "erase": "inpaint", "neutral": 60, "tint": 30, "halo": 5, "grow": 2, "border": 3, "boxes": erase},
            {"pic": "", "erase": "inpaint", "neutral": 110, "tint": 20, "shadow": 230, "grow": 1, "border": 2,
             "boxes": [b + [""] for b in extra]},
            {"pic": "", "erase": "none", "font": FONT, "pad": 0, "size": 17, "boxes": draw}]
    # whole text first, then written to a side file and swapped in, so a failure never leaves a broken table
    txt = json.dumps(t, ensure_ascii=False, indent=1, default=int)
    open(picedit.TABLE + ".new", "w", encoding="utf-8").write(txt)
    os.replace(picedit.TABLE + ".new", picedit.TABLE)
    print("staff pages done:", len([k for k in t if k.startswith("STAFF")]), "problems:", bad)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["lines"]:
        for i in [int(x) for x in a[1:]] or range(22):
            col, ls = split(lines(page(i)))
            print(f"STAFF{i:02d} name column {col}")
            for l in ls:
                print("   ", l)
    elif a[:1] == ["make"]:
        make()
    else:
        print(__doc__)
