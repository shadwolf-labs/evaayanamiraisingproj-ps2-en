#!/usr/bin/env python3
"""
Plays Rei's weeks by itself (test runs only): looks at each screenshot and presses the matching button.

  python -X utf8 tools/autoplay.py OUTDIR --state SLOT [--image ISO] [--minutes N] [--save SLOT]

Screens it knows (800x600 window shots):
  status screen (red Fatigue bar)     -> Cross (opens the menu)
  main menu                           -> Down until Schedule is lit, then Circle
  schedule grid, cursor on the days   -> Down (to OK)      (the game pre-fills the days)
  schedule grid, OK lit               -> Circle
  Yes/No window                       -> Down, Up, Circle (= Yes)
  anything else                       -> Circle (next line)
Every step's screenshot is kept as a small JPEG (OUTDIR/NNNN.jpg) with the action in OUTDIR/log.txt.
At each Sunday menu a state is saved (--save SLOT, default 22).
"""
import os
import sys
import time

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "ps2"))
sys.path.insert(0, HERE)
import pcsx2_ctl  # noqa: E402
from game import ORIGINAL  # noqa: E402


def mean(a, x0, y0, x1, y1):
    return a[y0:y1, x0:x1].reshape(-1, 3).mean(0)


def classify(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    if a.shape[:2] != (600, 800):
        return "other"
    g = a[372:500, 96:150].mean(2)          # Hira/Kata/Kanji column of the name / word keyboard
    if abs(g - KBD).mean() < 7:
        return "keyboard"
    ok, cancel = mean(a, 600, 196, 680, 212), mean(a, 690, 196, 780, 212)
    yn, sched, fat = mean(a, 596, 300, 676, 380), mean(a, 620, 432, 740, 458), mean(a, 560, 506, 760, 522)
    if fat[0] > 60 and fat[1] < 30:
        return "status"
    if cancel[0] > 110 and cancel[0] > cancel[1] + 30 and ok[1] > 100 and ok[1] > ok[0] + 40 and ok[1] > ok[2] + 20:
        return "grid_ok" if ok[1] > 170 else "grid"
    if sched[1] > 120 and sched[1] > sched[0] + 40:
        return "menu_sched"
    if sched[2] > 115 and sched[2] > sched[0] + 30:
        return "menu"
    if yn[2] > 110 and yn[0] < 45:
        return "yesno"
    return "other"


KBD = np.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), "kbd_patch.npy")).astype(float)

ACTIONS = {
    "keyboard": [("Circle", 0.4)] * int(os.environ.get("AYA_NAMELEN", "1")) + [("Up", 1)] + [("Right", 0.3)] * 11 + [("Circle", 3)],   # letters (AYA_NAMELEN, default 1), then OK
    "status": [("Cross", 4)],
    "menu": [("Down", 1)],
    "menu_sched": [("Circle", 4)],
    "grid": [("Down", 1)],
    "grid_ok": [("Circle", 3)],
    "yesno": [("Down", 1), ("Up", 1), ("Circle", 3)],
    "other": [("Circle", 2)],
    "stuck": [("Down", 1), ("Up", 1), ("Circle", 3)],
}


def main(argv):
    out = argv[0]
    image, state, minutes, slot = ORIGINAL, None, 9.5, 22
    if "--image" in argv:
        image = argv[argv.index("--image") + 1]
    if "--state" in argv:
        state = int(argv[argv.index("--state") + 1])
    if "--minutes" in argv:
        minutes = float(argv[argv.index("--minutes") + 1])
    if "--save" in argv:
        slot = int(argv[argv.index("--save") + 1])
    os.makedirs(out, exist_ok=True)
    log = open(os.path.join(out, "log.txt"), "a", encoding="utf-8")
    p = pcsx2_ctl.Pcsx2(image)
    t0 = time.time()
    n = len([f for f in os.listdir(out) if f.endswith(".jpg")])
    try:
        p.wait_ready()
        if state is not None:
            p.load_state(state)
            time.sleep(4)
        tmp = os.path.join(out, "_cur.png")
        last, same = None, 0
        while time.time() - t0 < minutes * 60:
            p.shot(tmp)
            kind = classify(tmp)
            im = Image.open(tmp).convert("RGB")
            im.resize((400, 300)).save(os.path.join(out, f"{n:04d}.jpg"), quality=80)
            if kind == "menu_sched":
                p.save_state(slot)          # Sunday, Schedule lit: start of a week
            cur = np.asarray(im.resize((80, 60))).astype(int)
            same = same + 1 if last is not None and np.abs(cur - last).mean() < 2 else 0
            last = cur
            if kind != "other" and same >= 6:
                kind = "other"              # a screen read wrongly (e.g. a red CG as the schedule grid)
                same = 0
            if kind == "other" and same >= 2:
                kind = "stuck"              # nothing moves: probably a choice window -> take the first answer
                same = 0
            log.write(f"{n:04d} {time.time() - t0:6.1f}s {kind}\n")
            log.flush()
            n += 1
            for b, w in ACTIONS[kind]:
                p.press(b)
                time.sleep(w)
        if "--end" in argv:
            p.save_state(int(argv[argv.index("--end") + 1]))   # where the run stopped
    finally:
        p.stop()
        log.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
