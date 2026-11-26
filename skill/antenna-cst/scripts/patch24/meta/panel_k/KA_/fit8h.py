# -*- coding: utf-8 -*-
"""Петля на другой высоте: кольцо и патч как в совместной подгонке fit8.json, свободны K, B петли (и её fr, Qr)."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2, pred8
V = pred8.V
out = {}
for tag in sys.argv[1:]:
    d = crm.load(tag)
    L = d["m"]["params"]["top2"]["am"]; h = d["m"]["params"]["top2"]["gm"]
    best = None
    for kb, ph in ((0.6, 180), (0.6, 120), (0.6, -120), (0.6, 60), (0.6, -60), (0.6, 0)):
        x0 = pred8.mk(L)
        x0.update(Kb=kb * np.cos(np.radians(ph)), Kbi=kb * np.sin(np.radians(ph)))
        p, info = crm2.fit(d, x0, ["Kb", "Kbi", "Bbre", "Bbim", "frb", "Qrb", "f1", "f2"], bounds=dict(Qrb=(4, 16), frb=(2.45, 2.65), f1=(V["f1"] - 0.02, V["f1"] + 0.02), f2=(V["f2"] - 0.02, V["f2"] + 0.02)))
        if best is None or info["cost"] < best[1]["cost"]:
            best = (p, info)
    p, info = best
    K = p["Kb"] + 1j * p["Kbi"]
    r = crm2.summ(p, "", quiet=True)
    s = crm.vswr(d["s"]); wm, bm = crm.band(d["f"], s <= 1.4); wem, bem = crm.band(d["fa"], d["ax"] >= 0.7)
    print("%-28s петля %.1f на %.1f: СКО %.4f | K %.2f%+.2fj (|K| %.2f, %4.0f гр) fr %.3f Qr %.1f B %.2f%+.2fj f1 %.3f f2 %.3f | модель w14 %3.0f полоса КЭ %s | расчёт w14 %3.0f полоса КЭ %s" % (
        tag, L, h, info["rms_s"], K.real, K.imag, abs(K), np.degrees(np.angle(K)), p["frb"], p["Qrb"], p["Bbre"], p["Bbim"], p["f1"], p["f2"],
        r["w14"] * 1e3, "%.3f-%.3f" % r["bE"] if r["bE"] else "-", wm * 1e3, "%.3f-%.3f" % bem if bem else "-"))
    out[tag] = p
try:
    old = json.load(open("fit8h.json"))
except Exception:
    old = {}
old.update(out)
json.dump(old, open("fit8h.json", "w"), indent=1)
