#!/usr/bin/env python3
"""
English title logo (user, 2026-12-22): the game's logo (LOGO.ACS logo.tex, 368x192, also blended into the
title screens TITLE0-2 at 142,36) redrawn with English words in the same style - blue panel, light-grey
boxes with blue letters, a red box and a navy box with grey letters, condensed bold serif like the logo's
own "NEON GENESIS EVANGELION" (kept as is, with "With").

  AYANAMI | RAISING (red)            (was 綾波 育成)
  NEON GENESIS EVANGELION | PROJECT  (was 新世紀エヴァンゲリオン 計画)
  With ASUKA SUPPLEMENTING (navy) PROJECT   (was With アスカ 補完 計画)

The panel outline (alpha) is not changed, so the new logo can replace the old one inside the title screens
exactly (title = background*(1-a) + logo*a).

  python -X utf8 tools/logo.py OUT.png     preview (scaled x3 on black)
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pics      # noqa: E402
import picedit   # noqa: E402

FONT = "C:/Windows/Fonts/timesbd.ttf"
S = 4                                   # supersampling
BLUE, GREY, RED = (58, 94, 128), (184, 184, 184), (131, 0, 19)
TOP_ROW, ROW2, BAR = (6, 73), (76, 143), (155, 186)      # y ranges (inclusive)
CAP = {TOP_ROW: 52, ROW2: 52, BAR: 24}                    # cap height per row (pixels)
PAD = 5                                                   # inside a box, left and right
BOLD = 0.022                                              # extra stroke, part of the font size


def original():
    b = pics.find("LOGO.ACS")
    return picedit.read(b, picedit.locate(b, ["logo.tex"]))[0]


def navy(a):
    m = (a[155:187, 185:265, 2] > 100) & (a[155:187, 185:265, 0] < 60)
    return tuple(int(v) for v in np.median(a[155:187, 185:265][m][:, :3], 0))


def text_img(word, cap):
    """word in the logo font, cap height = cap pixels, at S x; -> (L image, natural width)."""
    size = int(cap * S / 0.662)                          # Times caps are ~0.662 em
    f = ImageFont.truetype(FONT, size)
    sw = max(1, int(size * BOLD))                        # heavier strokes, like the logo's letters
    x0, y0, x1, y1 = f.getbbox(word, stroke_width=sw)
    top = f.getbbox("H", stroke_width=sw)[1]
    im = Image.new("L", (x1 - x0 + 2 * S, cap * S + 2 * sw + 2 * S), 0)
    ImageDraw.Draw(im).text((S - x0, S - top), word, font=f, fill=255, stroke_width=sw, stroke_fill=255)
    return im, x1 - x0


def put(a, box, word, ink, ground, squeeze):
    """Fill box (x0, y0, x1, y1 inclusive) with ground and centre word in ink, letters squeezed."""
    x0, y0, x1, y1 = box
    ring = a[y0 - 1:y1 + 2, x0 - 1:x1 + 2, :3].astype(float)     # soft 1-pixel edge, as the logo's boxes
    a[y0 - 1:y1 + 2, x0 - 1:x1 + 2, :3] = np.rint((ring + np.array(ground)) / 2)
    a[y0:y1 + 1, x0:x1 + 1, :3] = ground
    if not word:
        return
    cap = CAP[(y0, y1)] if (y0, y1) in CAP else CAP[BAR]
    im, w = text_img(word, cap)
    W = max(1, int(round(im.width * squeeze)))
    im = im.resize((W, im.height), Image.LANCZOS)
    bw, bh = (x1 - x0 + 1) * S, (y1 - y0 + 1) * S
    canvas = Image.new("L", (bw, bh), 0)
    canvas.paste(im, ((bw - W) // 2, (bh - im.height) // 2))
    cov = np.asarray(canvas.resize((x1 - x0 + 1, y1 - y0 + 1), Image.BOX), float)[..., None] / 255
    reg = a[y0:y1 + 1, x0:x1 + 1, :3].astype(float)
    a[y0:y1 + 1, x0:x1 + 1, :3] = np.clip(np.rint(reg * (1 - cov) + np.array(ink) * cov), 0, 255)


def natural(word, row):
    return text_img(word, CAP[row])[1] / S


def make():
    """-> new logo, RGBA (PS2 alpha, 128 = opaque), same size and outline as the original."""
    old = original()
    a = old.copy()
    nv = navy(old)
    # one squeeze for the two top rows, one for the bar, so the letters look alike within a row
    top_words = ("AYANAMI", "RAISING")
    avail = (348 - 6 + 1) - 2 - 4 * PAD                    # two boxes, 2 px gap
    sq_top = avail / sum(natural(w, TOP_ROW) for w in top_words)
    sq_top = min(sq_top, 0.42)
    w1 = int(round(natural("AYANAMI", TOP_ROW) * sq_top)) + 2 * PAD
    w1 = (348 - 6 + 1 - 2) * w1 // (w1 + int(round(natural("RAISING", TOP_ROW) * sq_top)) + 2 * PAD)
    a[4:146, 4:351, :3] = BLUE                              # clear the top panel's inside ...
    a[75:146, 4:143] = old[75:146, 4:143]                   # ... but keep NEON GENESIS EVANGELION
    put(a, (6, 6, 6 + w1 - 1, 73), "AYANAMI", BLUE, GREY, sq_top)
    put(a, (6 + w1 + 2, 6, 348, 73), "RAISING", GREY, RED, sq_top)
    put(a, (145, 76, 348, 143), "PROJECT", BLUE, GREY, sq_top)
    # bottom bar: keep "With" (x 2-78)
    bar = [("ASUKA", BLUE, GREY), ("SUPPLEMENTING", GREY, nv), ("PROJECT", BLUE, GREY)]
    x0, x1 = 80, 348
    avail = (x1 - x0 + 1) - 2 * 2 - 2 * PAD * len(bar)
    sq = min(avail / sum(natural(w, BAR) for w, _, _ in bar), 0.5)
    widths = [int(natural(w, BAR) * sq) + 2 * PAD for w, _, _ in bar]
    extra = (x1 - x0 + 1) - 2 * 2 - sum(widths)
    widths[1] += extra                                      # rounding left-over to the middle box
    a[153:189, 79:351, :3] = BLUE
    x = x0
    for (w, ink, ground), bw in zip(bar, widths):
        put(a, (x, 155, x + bw - 1, 186), w, ink, ground, sq)
        x += bw + 2
    a[..., 3] = old[..., 3]
    return a


def blend_into(pic, at, new=None):
    """Replace the old logo inside a title screen (RGBA array, edited in place) by the new one."""
    old = original().astype(float)
    new = (make() if new is None else new).astype(float)
    x, y = at
    al = old[..., 3:4] / 128.0
    reg = pic[y:y + 192, x:x + 368, :3].astype(float)
    pic[y:y + 192, x:x + 368, :3] = np.clip(np.rint(reg + al * (new[..., :3] - old[..., :3])), 0, 255)


def main(out):
    a = make()
    v = a.copy()
    v[..., 3] = np.minimum(255, v[..., 3].astype(int) * 2)
    im = Image.fromarray(v)
    bg = Image.new("RGBA", im.size, (0, 0, 0, 255))
    bg.alpha_composite(im)
    bg.resize((im.width * 3, im.height * 3), Image.NEAREST).save(out)


if __name__ == "__main__":
    main(sys.argv[1])
