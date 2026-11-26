# -*- coding: utf-8 -*-
"""Совместная подгонка петли по нескольким расчётам K8, отличающимся длиной петли: frb = frb0 + sl*(L - 34.9).
Кольцо закреплено (ring25g22.json) либо его связь и частота слегка свободны (--ring)."""
import sys, json
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm, crm2
R0 = json.load(open("ring25g22.json"))
tags = [t for t in sys.argv[1:] if not t.startswith("--")]
D = [crm.load(t) for t in tags]
Ls = [d["m"]["params"]["top2"]["am"] for d in D]
free = ["Kb", "Kbi", "frb", "Qrb", "Bbre", "Bbim", "f1", "f2", "sl"]
ringfree = "--ring" in sys.argv
if ringfree:
    free += ["sr", "dfr", "Qr"]
lo = dict(Kb=-20, Kbi=-20, frb=2.3, Qrb=3, Bbre=-4, Bbim=-4, f1=2.2, f2=2.35, sl=-0.08, sr=0.6, dfr=-0.12, Qr=3.5)
hi = dict(Kb=20, Kbi=20, frb=3.3, Qrb=40, Bbre=4, Bbim=4, f1=2.4, f2=2.6, sl=0.01, sr=1.5, dfr=0.12, Qr=9)
def mk(x, L):
    v = dict(zip(free, x))
    p = dict(R0)
    p.update(Kb=v["Kb"], Kbi=v["Kbi"], frb=v["frb"] + v["sl"] * (L - 34.9), Qrb=v["Qrb"], Bbre=v["Bbre"], Bbim=v["Bbim"], f1=v["f1"], f2=v["f2"])
    if ringfree:
        for k in ("K1", "K1i", "K2", "K2i"):
            p[k] = R0[k] * v["sr"]
        for k in ("Bre", "Bim", "B2re", "B2im"):
            p[k] = R0[k] * np.sqrt(v["sr"])
        p["fr1"] = R0["fr1"] + v["dfr"]; p["fr2"] = R0["fr2"] + v["dfr"]; p["Qr1"] = p["Qr2"] = v["Qr"]
    return p
def res(x):
    out = []
    for d, L in zip(D, Ls):
        p = mk(x, L)
        sel = (d["f"] >= 2.2) & (d["f"] <= 2.8)
        f, s = d["f"][sel][::4], d["s"][sel][::4]
        r = crm2.s11(p, f) - s
        E1, E2 = crm2.fields(p, d["ff"])
        e = np.log(E2 / E1 / (d["E2"] / d["E1"]))
        w = 3.0 / np.sqrt(len(d["ff"])) * np.sqrt(len(f)) * 0.1
        a1 = np.log(np.abs(E1) * crm.CF(d["ff"]) / np.abs(d["E1"])); a2 = np.log(np.abs(E2) * crm.CF(d["ff"]) / np.abs(d["E2"]))
        out += [r.real, r.imag, w * e.real, w * e.imag, w * a1, w * a2]
    return np.concatenate(out)
best = None
for frb in (2.45, 2.55, 2.65, 2.8, 3.0):
    for kb, ph in ((0.5, 180), (0.5, -90), (1.0, -45), (1.0, 120), (2.0, 0)):
        for sl in (-0.05, -0.02):
            x0 = dict(Kb=kb * np.cos(np.radians(ph)), Kbi=kb * np.sin(np.radians(ph)), frb=frb, Qrb=8.0, Bbre=-0.3, Bbim=-0.3, f1=R0["f1"], f2=R0["f2"], sl=sl, sr=1.0, dfr=0.0, Qr=R0["Qr1"])
            x = np.array([x0[n] for n in free]); l = np.array([lo[n] for n in free]); h = np.array([hi[n] for n in free])
            try:
                o = least_squares(res, np.clip(x, l + 1e-6, h - 1e-6), bounds=(l, h), x_scale=np.maximum(np.abs(x), 0.05), max_nfev=2000)
            except Exception as e:
                continue
            if best is None or o.cost < best.cost:
                best = o
v = dict(zip(free, best.x))
print("совместная подгонка по", tags, "стоимость %.4f" % best.cost)
print("  " + " ".join("%s=%.4g" % kv for kv in v.items()))
for d, L, t in zip(D, Ls, tags):
    p = mk(best.x, L)
    E1, E2 = crm2.fields(p, d["ff"])
    dph = np.degrees(np.angle(E2 / E1 / (d["E2"] / d["E1"])))
    sel = (d["f"] >= 2.2) & (d["f"] <= 2.8)
    print("  %s: СКО s11 %.4f, ошибка фазы %s" % (t, np.sqrt(np.mean(np.abs(crm2.s11(p, d["f"][sel]) - d["s"][sel]) ** 2)), " ".join("%+.0f" % q for q in dph)))
    crm2.summ(p, "     модель")
json.dump(dict(v=v, free=free, ringfree=ringfree, tags=tags), open("fit8%s.json" % ("r" if ringfree else ""), "w"), indent=1)
