r"""The whole script in one workbook: script/Ayanami_script.xlsx (not in git: game text).
Sheets: Script (every distinct line of the four scripts: id, kind, file/label, speaker, voice, Japanese,
English, uses), Program (the program's own text: id, group, Japanese, English).

  python -X utf8 tools/script_xlsx.py
"""
import glob
import json
import os
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from game import ROOT  # noqa: E402

KINDS = {0x0A: "message", 0x3D: "choice", 0x74: "word"}


def cell(v):
    if not isinstance(v, str):
        return v
    return "".join("{x%02x}" % ord(c) if ord(c) < 32 and c != "\n" else c for c in v)


def load(pattern):
    en = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "script", "en", pattern))):
        en.update({k: v for k, v in json.load(open(p, encoding="utf-8")).items() if not k.startswith("_")})
    return en


def main():
    ids = json.load(open(os.path.join(ROOT, "script", "ids.json"), encoding="utf-8"))
    sp = json.load(open(os.path.join(HERE, "speakers.json"), encoding="utf-8"))
    en = load("[0-9]*.json")
    wb = Workbook()
    ws = wb.active
    ws.title = "Script"
    ws.append(["id", "kind", "file / label", "speaker", "voice", "Japanese", "English", "uses"])
    for k, e in ids.items():
        ws.append([k, KINDS.get(e["op"], hex(e["op"])), f'{e["file"]} / {e["label"]}',
                   sp.get(e["speaker"], e["speaker"]) if e["speaker"] else "", e.get("voice") or "",
                   cell(e["speech"]), cell(en.get(k) or ""), e.get("n", 1)])
    prog = json.load(open(os.path.join(ROOT, "script", "program.json"), encoding="utf-8"))
    pen = load("P*.json")
    ws2 = wb.create_sheet("Program")
    ws2.append(["id", "group", "address", "Japanese", "English"])
    for k, e in prog.items():
        ws2.append([k, e["group"], e["addr"], cell(e["jp"]), cell(pen.get(k) or "")])
        if pen.get(k + "+"):
            ws2.append([k + "+", e["group"] + " (sentence piece)", "", "", cell(pen[k + "+"])])
    for s, widths in ((ws, [9, 9, 26, 12, 7, 60, 70, 6]), (ws2, [9, 12, 9, 50, 60])):
        for i, w in enumerate(widths):
            s.column_dimensions[chr(65 + i)].width = w
        for c in s[1]:
            c.font = Font(bold=True)
        for row in s.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical="top")
        s.freeze_panes = "A2"
    out = os.path.join(ROOT, "script", "Ayanami_script.xlsx")
    wb.save(out)
    done = sum(1 for k in ids if en.get(k))
    print(f"{out}: {len(ids)} script lines ({done} in English), {len(prog)} program texts ({len(pen)} in English)")


if __name__ == "__main__":
    main()
