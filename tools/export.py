#!/usr/bin/env python3
"""
Export the scripts' Japanese text for translation: script/ids.json + script/batches/NNN.tsv.

Strings (tools/scd.py): 0x0A messages, 0x3D choices, 0x74 keyword words, in AYA/ASUKA/BATTLE/TITLE.SCD.
One Japanese text = one id (its first place, files in the order A AYA, S ASUKA, B BATTLE, T TITLE, then code
order); every place gets the same English. Ids: A00001, S00001 ...

A message "\\rNAME「speech」" is split: the speaker NAME (docs/GLOSSARY.md "Speakers", put back by the build as
`Name: "speech"`) and the speech, which is what translators see. Others (narration) are translated whole.

ids.json: {id: {"jp": text without the leading \\r, "op": 10/61/116, "speaker": NAME or "", "file": ...,
               "label": first label, "voice": voice number or 0, "n": places, "where": [[file, code offset], ...]}}
Batches: story order (by file and label), about BATCH_CHARS Japanese characters each, never splitting a label.
  python -X utf8 -I tools/export.py
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import scd  # noqa: E402
from game import ROOT  # noqa: E402

FILES = [("A", "AYA.SCD"), ("S", "ASUKA.SCD"), ("B", "BATTLE.SCD"), ("T", "TITLE.SCD")]
TEXT_OPS = (0x0A, 0x3D, 0x74)
BATCH_CHARS = 3500
SPEECH = re.compile(r"^([^「」『』\r]{1,14})「(.*)」$", re.S)


def split_speaker(t):
    m = SPEECH.match(t)
    if m and "「" not in m.group(2):
        return m.group(1), m.group(2)
    return "", t


def strings():
    """Yield (file letter, file, label, ins, arg index, text, voice) in code order."""
    for letter, f in FILES:
        s = scd.Script(open(os.path.join(ROOT, "work", "data", f), "rb").read())
        labels = {}
        for nm, off in s.labels:
            labels.setdefault(off, nm.rstrip(b"\0").decode("latin-1"))
        label, voice = "", 0
        for i in s.ins:
            label = labels.get(i.off, label)
            if i.op == 0x1C:
                voice = i.args[0][1]
            if i.op in TEXT_OPS:
                for j, (k, v) in enumerate(i.args):
                    if k == "s" and any(b >= 0x80 for b in v):
                        yield letter, f, label, i, j, scd.sjis(v), voice
                voice = 0 if i.op == 0x0A else voice


def main():
    ids, by_text, order = {}, {}, []
    count = {}
    for letter, f, label, ins, j, t, voice in strings():
        t = t[1:] if t.startswith("\r") else t
        where = [f, ins.off]
        if t in by_text:
            e = ids[by_text[t]]
            e["n"] += 1
            e["where"].append(where)
            continue
        count[letter] = count.get(letter, 0) + 1
        i = f"{letter}{count[letter]:05d}"
        spk, speech = split_speaker(t) if ins.op == 0x0A else ("", t)
        ids[i] = {"jp": t, "op": ins.op, "speaker": spk, "speech": speech, "file": f, "label": label,
                  "voice": voice if ins.op == 0x0A else 0, "n": 1, "where": [where]}
        by_text[t] = i
        order.append(i)
    sdir = os.path.join(ROOT, "script")
    os.makedirs(os.path.join(sdir, "batches"), exist_ok=True)
    json.dump(ids, open(os.path.join(sdir, "ids.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    # batches: whole labels, story order
    groups, cur = [], []
    last = None
    for i in order:
        key = (ids[i]["file"], ids[i]["label"])
        if key != last and cur and sum(len(ids[x]["speech"]) for x in cur) >= BATCH_CHARS:
            groups.append(cur)
            cur = []
        cur.append(i)
        last = key
    if cur:
        groups.append(cur)
    for n, g in enumerate(groups, 1):
        with open(os.path.join(sdir, "batches", f"{n:03d}.tsv"), "w", encoding="utf-8", newline="\n") as w:
            w.write("id\tkind\tlabel\tspeaker\tvoice\tjapanese\n")
            for i in g:
                e = ids[i]
                kind = {0x0A: "msg", 0x3D: "choice", 0x74: "word"}[e["op"]]
                jp = e["speech"].replace("\t", " ")
                w.write(f"{i}\t{kind}\t{e['label']}\t{e['speaker']}\t{e['voice'] or ''}\t{jp}\n")
    chars = sum(len(e["speech"]) for e in ids.values())
    print(f"{len(ids)} ids ({', '.join(f'{k} {v}' for k, v in count.items())}), {chars:,} characters, "
          f"{len(groups)} batches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
