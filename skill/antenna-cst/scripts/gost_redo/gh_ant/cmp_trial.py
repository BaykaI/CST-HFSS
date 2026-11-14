# -*- coding: utf-8 -*-
"""Сравнение PNG черновой перерисовки (_trial) с листами в пакетах: какие листы изменились."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, r"C:\WORK\gh_ant")
import ghpkg as g
T = Path(r"C:\WORK\gost_redo\gh_ant\_trial")
for d in sorted(T.iterdir()):
    A = g.load_ant(d.name)
    PK = Path(g.load_state(A)["package"]["path"]) / "03_Чертежи"
    for f in sorted(d.glob("Лист*.png")):
        o = PK / f.name
        if not o.exists():
            print("НОВЫЙ", d.name, f.name); continue
        a = np.asarray(Image.open(f).convert("L"), float); b = np.asarray(Image.open(o).convert("L"), float)
        diff = (np.abs(a - b) > 40).sum() if a.shape == b.shape else -1
        print("%-26s %-28s %s" % (d.name, f.name, "без изменений" if diff == 0 else "ИЗМЕНЁН (%d пикс.)" % diff))
