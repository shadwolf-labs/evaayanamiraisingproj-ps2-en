"""
Measure and wrap English for the game's text box.

Widths come from the game's font (SAMPLE.PF block 0, ASCII 0x20-0x7E, per-glyph metrics, advance = short at +12)
plus the pitch 2.0 that CFontDraw sets (scePFontSetPitch). The message window (CEvMsgWin::Draw 0x1D1B00) draws
at scale 1.0 with a line width of 450 units (scale 0.8 / 360 for its other type: the same 450 unscaled units),
3 rows per box. Codes are expanded at run time (EmbeddingString): we assume a width for each.
"""
import os
import re
import struct

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PITCH = 2
LINE_W = 450
ROWS = 3
# assumed widths of run-time insertions (units)
CODE_W = {"\\1": 170, "\\2": 170, "\\3": 90, "\\4": 40, "\\i": 160, "\\d": 160}
DOLLAR_W, R_W = 110, 40
CODE = re.compile(r"\\[1234id]|\$[0-7]|R[0-3]")
_adv = None


def advances():
    global _adv
    if _adv is None:
        d = open(os.path.join(ROOT, "work", "data", "SAMPLE.PF"), "rb").read()
        b = struct.unpack_from("<I", d, 0x5C)[0]
        mp, me = struct.unpack_from("<I", d, b + 0x3C)[0], struct.unpack_from("<I", d, b + 0x44)[0]
        _adv = {}
        for c in range(0x20, 0x7F):
            g = struct.unpack_from("<H", d, b + mp + (c - 0x20) * 2)[0]
            _adv[chr(c)] = struct.unpack_from("<h", d, b + me + g * 16 + 12)[0] + PITCH
    return _adv


def width(s):
    a = advances()
    w, i = 0, 0
    while i < len(s):
        m = CODE.match(s, i)
        if m:
            t = m.group()
            w += CODE_W.get(t, DOLLAR_W if t[0] == "$" else R_W)
            i = m.end()
        else:
            w += a.get(s[i], 26)
            i += 1
    return w


def wrap(text, line_w=LINE_W):
    """Word-wrap into rows of at most line_w units (a word longer than a row is cut)."""
    rows = []
    for para in text.split("\n"):
        cur = ""
        for word in para.split(" "):
            cand = word if not cur else cur + " " + word
            if width(cand) <= line_w:
                cur = cand
                continue
            if cur:
                rows.append(cur)
            cur = word
            while width(cur) > line_w:            # very long word: cut
                k = len(cur)
                while k > 1 and width(cur[:k]) > line_w:
                    k -= 1
                rows.append(cur[:k])
                cur = cur[k:]
        rows.append(cur)
    return rows


ABBREV = {"Mt", "Mr", "Mrs", "Ms", "Dr", "Lt", "St", "Prof", "No", "vs", "Capt", "Sgt"}


def _ends(text):
    """Positions just after a sentence end ('. ', '? ', '! ', '...' + space), where a box may end."""
    out = []
    for i in range(1, len(text) - 1):
        if text[i] == " " and text[i - 1] in ".?!)" and text[i + 1] != " ":
            if text[i - 1] == "." and text[:i - 1].split(" ")[-1] in ABBREV:
                continue                     # "Mt. Asama" is no sentence end
            out.append(i)
    return out


def boxes(text, line_w=LINE_W, rows=ROWS):
    """Split text into as few boxes of `rows` rows as possible; returns box texts (rows joined by \\n).
    A message that needs more than one box is split at a sentence end when every box then still fits
    (the most even split wins); otherwise the rows are shared out evenly (4 rows -> 2 + 2, not 3 + 1)."""
    r = wrap(text, line_w)
    if len(r) <= rows:
        return ["\n".join(r)]
    n = -(-len(r) // rows)
    best = None
    if n == 2:
        for i in _ends(text):
            a, b = wrap(text[:i], line_w), wrap(text[i + 1:], line_w)
            if len(a) <= rows and len(b) <= rows:
                score = abs(len(a) - len(b)) * 1000 + abs(i - len(text) // 2)
                if best is None or score < best[0]:
                    best = (score, ["\n".join(a), "\n".join(b)])
    if best:
        return best[1]
    per = -(-len(r) // n)
    return ["\n".join(r[i:i + per]) for i in range(0, len(r), per)]
