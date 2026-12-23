"""
English name entry (player's surname and given name).

The game's keyboard has four boards (FontTb at 0x219B70, 0xC0 bytes = 96 two-byte entries each): hiragana,
katakana, kanji readings, letters/digits/symbols (full-width). CEditLine::Add always stores two bytes
(one double-byte character); names were limited to 6 bytes (3 kanji).
Changes:
- letter board: full-width A-Z / 0-9 / common symbols become single-byte ASCII (entry = char, 0).
- CEditLine::Add (0x1CAB10) and Del (0x1CAB90) jump to new code: Add stores one byte for a single-byte entry
  and makes a letter typed after another letter lower case (typing I-K-A-R-I gives "Ikari"); Del removes one
  whole character (one or two bytes). The new code sits where the Japanese line-break helpers were
  (IsGyoutouKinsoku.. StrKinsokuCopy, 0x195C00-0x195F38), unused since tools/wordwrap.py.
- name length: the limit 6 is in characters (the edit line gets 2 x 6 = 12 bytes): 12 English letters; the
  name buffers hold 14 / 17 bytes. Not changed (10 would allow 20 bytes and overflow the surname buffer).
- default names 名無 / 次郎 (0x24BF90 / 0x24BF98, 8-byte slots) -> "Nanashi" / "Jiro".
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ps2"))
from mipsasm import assemble  # noqa: E402

FONTTB = 0x219B70
BOARD3 = FONTTB + 3 * 0xC0
CODE_AT, CODE_SIZE = 0x195C00, 0x338
ADD, DEL = 0x1CAB10, 0x1CAB90

FULL = {}
for i in range(26):
    FULL[chr(0xFF21 + i)] = chr(0x41 + i)
for i in range(10):
    FULL[chr(0xFF10 + i)] = chr(0x30 + i)
FULL.update({"（": "(", "）": ")", "！": "!", "？": "?", "％": "%", "＆": "&", "／": "/", "．": ".",
             "；": ";", "：": ":", "＋": "+", "－": "-", "＃": "#", "＝": "=", "＠": "@", "＊": "*",
             "、": ",", "。": ".", "“": '"', "”": '"', "＜": "<", "＞": ">", "～": "~", "＿": "_",
             "＾": "^"})                       # ＼ ￥ stay double-byte (\ is a text code)

SRC = """
add:                          # a0 = CEditLine*, a1 = 2-byte entry
    lw    v0, 0x10(a0)        # count
    lw    v1, 0x14(a0)        # limit
    slt   t0, v0, v1
    beq   t0, zero, add_no
    lbu   t1, 0(a1)
    lbu   t2, 1(a1)
    bne   t2, zero, add_two
    nop
    blez  v0, add_one         # first letter keeps its case
    addiu t3, t1, -65
    sltiu t3, t3, 26          # 'A'..'Z' ?
    beq   t3, zero, add_one
    addu  t4, a0, v0
    lbu   t4, 0x17(t4)        # previous byte
    addiu t5, t4, -65
    sltiu t6, t5, 26
    addiu t5, t4, -97
    sltiu t5, t5, 26
    or    t6, t6, t5          # previous is a letter -> lower case
    beq   t6, zero, add_one
    nop
    addiu t1, t1, 32
add_one:
    addu  t3, a0, v0
    sb    t1, 0x18(t3)
    b     add_end
    addiu v0, v0, 1
add_two:
    addu  t3, a0, v0
    sb    t1, 0x18(t3)
    sb    t2, 0x19(t3)
    addiu v0, v0, 2
add_end:
    sw    v0, 0x10(a0)
    slt   t0, v0, v1
    bne   t0, zero, add_yes
    nop
    lw    t3, 0x38(a0)
    sw    zero, 0x84(t3)
add_yes:
    jr    ra
    addiu v0, zero, 1
add_no:
    jr    ra
    move  v0, zero

del:                          # a0 = CEditLine*
    lw    v0, 0x10(a0)
    blez  v0, del_no
    move  t0, zero            # i
    move  t1, zero            # start of the last character
del_scan:
    slt   t2, t0, v0
    beq   t2, zero, del_cut
    addu  t3, a0, t0
    lbu   t3, 0x18(t3)
    move  t1, t0
    sltiu t4, t3, 0x81
    bne   t4, zero, del_1
    sltiu t4, t3, 0xA0
    bne   t4, zero, del_2
    sltiu t4, t3, 0xE0
    bne   t4, zero, del_1
    nop
del_2:
    b     del_scan
    addiu t0, t0, 2
del_1:
    b     del_scan
    addiu t0, t0, 1
del_cut:
    sw    t1, 0x10(a0)
del_zero:
    slt   t2, t1, v0
    beq   t2, zero, del_done
    addu  t3, a0, t1
    sb    zero, 0x18(t3)
    b     del_zero
    addiu t1, t1, 1
del_done:
    lw    t3, 0x38(a0)
    addiu t4, zero, 1
    sw    t4, 0x84(t3)
    jr    ra
    addiu v0, zero, 1
del_no:
    jr    ra
    move  v0, zero
"""


def code():
    c, labels = assemble(SRC, origin=CODE_AT, ee=True)
    if len(c) > CODE_SIZE:
        raise SystemExit(f"nameentry: {len(c)} bytes > {CODE_SIZE}")
    return c, labels


def jump(target):
    """j target ; nop"""
    return ((0x02 << 26) | ((target >> 2) & 0x3FFFFFF)).to_bytes(4, "little") + bytes(4)


def board(orig):
    """New letter board bytes from the original 0xC0 bytes."""
    out = bytearray(orig)
    for i in range(0, 0xC0, 2):
        b = bytes(orig[i:i + 2])
        if b[0] < 4:
            continue
        try:
            ch = b.decode("cp932")
        except UnicodeDecodeError:
            continue
        if ch in FULL:
            out[i:i + 2] = FULL[ch].encode("ascii") + b"\0"
    return bytes(out)
