# -*- coding: utf-8 -*-
"""Только нижняя решётка: подгонка двух мод патча (без кольца). Сдвиги мод и разнос."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm
b0 = json.load(open("fit0.json"))["b0"]["p"]
out = {}
print("%-18s %-28s %6s %6s %6s | %5s %5s %5s %5s | df1 df2 разнос | фаза(2,45) КЭ(2,45) K(2,45)" % ("тег", "решётка", "f1", "f2", "СКО", "Q1", "Q2", "R1", "R2"))
for tag in sys.argv[1:]:
    try:
        d = crm.load(tag)
    except Exception as e:
        print(tag, "нет"); continue
    fix = dict(crm.NORING); fix.update(tau=b0["tau"], a=b0["a"])
    p, info = crm.fit(d, dict(b0), fix, 1)
    par = d["m"]["params"]
    lo = par.get("low")
    q = lo if (lo and "--low" in sys.argv) else par
    desc = "%dx%d %g@%g cc%s r%g t%g" % (q["Nm"], q["Nm"], q["am"], q["gm"], q.get("ccut") or 0, q.get("rot") or 0, q["tm"])
    i = int(np.argmin(np.abs(d["ff"] - 2.45)))
    R = d["E2"][i] / d["E1"][i]
    print("%-18s %-28s %6.3f %6.3f %6.4f | %5.1f %5.1f %5.1f %5.1f | %+4.0f %+4.0f %4.0f | %4.0f %5.2f %5.2f" % (
        tag, desc, p["f1"], p["f2"], info["rms_s"], p["Q1"], p["Q2"], p["R1"], p["R2"], (p["f1"] - b0["f1"]) * 1e3, (p["f2"] - b0["f2"]) * 1e3,
        (p["f2"] - p["f1"]) * 1e3, np.degrees(np.angle(R)), float(np.interp(2.45, d["fa"], d["ax"])), float(np.interp(2.45, d["f"], crm.vswr(d["s"])))))
    out[tag] = p
try:
    old = json.load(open("fit_grid.json"))
except Exception:
    old = {}
old.update(out)
json.dump(old, open("fit_grid.json", "w"), indent=1)
