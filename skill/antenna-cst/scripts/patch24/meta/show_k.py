# -*- coding: utf-8 -*-
"""show_k.py <шаблон тега>...: кривые K_стU и КЭ на оси, цель kbw для расчётов, чьи теги начинаются с шаблонов."""
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta")
import msobj
fq = np.arange(2.25, 2.90, 0.05)
print("f".ljust(20), " ".join("%5.2f" % q for q in fq))
rows = []
for d in sorted(Path(r"C:\WORK\patch24\meta\runs").iterdir()):
    if any(d.name.startswith(p) for p in sys.argv[1:]) and (d / "metrics.json").exists():
        dd = msobj.load(d.name); J, s = msobj.evaluate("kbw", dd); rows.append((J, d.name, dd, s))
for J, t, dd, s in sorted(rows, key=lambda r: r[0]):
    b = s["K14"]; b2 = s["K2"]
    print("%-20s" % t, " ".join("%5.2f" % v for v in np.interp(fq, dd["f"], dd["k"])),
          "| J %.2f K1,4 %s (%3.0f) K2 %3.0f Kmax %.2f" % (J, ("%.3f-%.3f" % b) if b else "-", s["wK"] * 1e3, s["w2"] * 1e3, s["Kmax"]))
    print("%-20s" % "   КЭ", " ".join("%5.2f" % v for v in np.interp(fq, dd["fa"], dd["axis"])),
          "| КЭ0,7 %s (%2.0f) Ec %.2f G %.2f яч %s" % (("%.3f-%.3f" % s["E07"]) if s["E07"] else "-", s["wE"] * 1e3, s["Ecore_min"], s["G_mean"], (dd["m"].get("mesh") or {}).get("nwl")))
