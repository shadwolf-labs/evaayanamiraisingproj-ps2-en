#!/usr/bin/env python3
"""
Put the English into the scripts: work/data/*.SCD + script/en/*.json -> work/build/data/*.SCD

  python -X utf8 -I tools/scdtext.py [--test]

- 0x0A message: `Speaker: "speech"` (tools/speakers.json; narration as is), word-wrapped by tools/textfit.py
  (rows joined by \\n, which StrKinsoku honours), leading \\r kept. A message longer than one box (3 rows) becomes
  several: after the first 0x0A we insert [0x0B wait for a key, 0x0A next box] for each further box, so the
  script's own wait/close after it applies to the last box. Jumps and labels are re-laid by scd.Script.build().
- 0x3D choice: the English as is; a choice window that would run off the right edge is moved left (fit_choices). 0x74 word (a word Rei learns, goes into the program's dictionary): the English as is.
- Ids without English keep the Japanese.
--test: every message without English becomes a short English placeholder naming its id (to see layout in game).
"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scd  # noqa: E402
import textfit  # noqa: E402
from export import split_speaker  # noqa: E402
from game import ROOT  # noqa: E402

SPEAKERS = json.load(open(os.path.join(HERE, "speakers.json"), encoding="utf-8"))
SPEAKER_FIX = json.load(open(os.path.join(HERE, "speaker_fix.json"), encoding="utf-8"))
FILES = ["AYA.SCD", "ASUKA.SCD", "BATTLE.SCD", "TITLE.SCD"]


def load_english():
    en = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "script", "en", "*.json"))):
        for k, v in json.load(open(p, encoding="utf-8")).items():
            if not k.startswith("_") and v is not None:
                en[k] = v
    return en


def enc(s):
    return s.encode("cp932")


def message_boxes(e, text, i=None):
    sp = SPEAKER_FIX.get(i, e["speaker"])
    if sp:
        text = text.replace('"', "'")           # quotes inside speech become single quotes (decision 21)
        text = f'{SPEAKERS[sp]}: "{text}"'
    if os.environ.get("AYA_NOWRAP"):            # test only: leave the wrapping to the game
        return [text]
    return textfit.boxes(text)


MOVED = []           # filled by build(): choice windows moved left
RIGHT = 612          # rightmost x a choice window may reach (inside the TV-safe area of the 640-wide screen)


def fit_choices(ins_list):
    """A choice window (0x3B x,y then 0x3D texts) placed for short Japanese may run off the right edge with the
    English: move it left just enough. Window right edge ~ x + 19 + 26*ceil(text width/26) + 30 (measured,
    captures/t43, t57). Returns [(old x, new x, widest text)]."""
    moved = []
    for i, ins in enumerate(ins_list):
        if ins.op != 0x3B or ins.args[0][0] != "v":
            continue
        texts = []
        for x in ins_list[i + 1:i + 20]:
            if x.op == 0x3D:
                texts.append(x.args[1][1].rstrip(b"\0").decode("cp932"))
            elif x.op in (0x3E, 0x0A):
                break
        if not texts:
            continue
        w = max(textfit.width(t) for t in texts)
        x0 = ins.args[0][1]
        right = x0 + 19 + 26 * -(-w // 26) + 30
        if right > RIGHT:
            nx = max(0, x0 - (right - RIGHT))
            ins.args[0] = ("v", nx)
            moved.append((x0, nx, max(texts, key=textfit.width)))
    return moved


def build(outdir, test=False):
    ids = json.load(open(os.path.join(ROOT, "script", "ids.json"), encoding="utf-8"))
    by_jp = {e["jp"]: i for i, e in ids.items()}
    en = load_english()
    os.makedirs(outdir, exist_ok=True)
    stats = {}
    for f in FILES:
        s = scd.Script(open(os.path.join(ROOT, "work", "data", f), "rb").read())
        new, done, extra = [], 0, 0
        for ins in s.ins:
            new.append(ins)
            if ins.op not in (0x0A, 0x3D, 0x74):
                continue
            k = 0 if ins.op == 0x0A else 1
            raw = scd.sjis(ins.args[k][1])
            jp = raw[1:] if raw.startswith("\r") else raw
            i = by_jp.get(jp)
            if i is None:
                continue
            t = en.get(i)
            if t is None and test and ins.op == 0x0A:
                t = f"[{i}] (not translated yet)"
            if t is None:
                continue
            done += 1
            if ins.op in (0x3D, 0x74):
                ins.args[k] = ("s", enc(t) + b"\0")
                continue
            bx = message_boxes(ids[i], t, i)
            lead = "\r" if raw.startswith("\r") else ""
            ins.args[0] = ("s", enc(lead + bx[0]) + b"\0")
            for b in bx[1:]:
                new.append(scd.Ins(None, 0x0B, []))
                new.append(scd.Ins(None, 0x0A, [("s", enc("\r" + b) + b"\0")]))
                extra += 1
        MOVED.extend((f,) + m for m in fit_choices(new))
        s.ins = new
        open(os.path.join(outdir, f), "wb").write(s.build())
        stats[f] = (done, extra)
    return stats


def main(argv):
    out = os.path.join(ROOT, "work", "build", "data")
    st = build(out, test="--test" in argv)
    moved = MOVED
    for f, (d, x) in st.items():
        print(f"{f}: {d} texts in English, {x} extra boxes")
    print(f"choice windows moved left to fit: {len(moved)}")
    for m in moved:
        print("  ", m)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
