# -*- coding: utf-8 -*-
"""Одна петля одной поляризации (u: вдоль d1 -> связь только с модой 1; v: вдоль d2 -> только с модой 2).
fit3.py u|v тег...   Патч: Q, R, кабель по b0; f1, f2, X0, X1 свободны."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm
b0 = json.load(open("fit0.json"))["b0"]["p"]
pol = sys.argv[1]
out = {}
for tag in sys.argv[2:]:
    d = crm.load(tag)
    fix = {k: b0[k] for k in ("tau", "a", "Q1", "Q2", "R1", "R2")}
    if pol == "u":
        fix.update(K2=0.0, K2i=0.0, fr2=2.7, Qr2=5.0, B2re=0.0, B2im=0.0)
    else:
        fix.update(K1=0.0, K1i=0.0, fr1=2.7, Qr1=5.0, Bre=0.0, Bim=0.0)
    best = None
    for fr in (2.45, 2.6, 2.75, 2.9, 3.1):
        for K in (0.5, 1.5):
            for Qr in (5, 12):
                x0 = dict(b0, K1=-0.2 * K, K1i=-K, K2=-0.2 * K, K2i=-K, fr1=fr, fr2=fr, Qr1=Qr, Qr2=Qr, Bre=-0.4, Bim=-0.7, B2re=-0.4, B2im=-0.7)
                try:
                    p, info = crm.fit(d, x0, fix, 1, bounds=dict(fr1=(2.3, 3.4), fr2=(2.3, 3.4), Qr1=(3, 40), Qr2=(3, 40),
                                                                 Bre=(-4, 4), Bim=(-4, 4), B2re=(-4, 4), B2im=(-4, 4)))
                except Exception as e:
                    continue
                if best is None or info["cost"] < best[1]["cost"]:
                    best = (p, info)
    p, info = best
    i = 1 if pol == "u" else 2
    K = p["K%d" % i] + 1j * p["K%di" % i]
    g = 1 / (1 + 1j * p["Qr%d" % i] * (2.45 / p["fr%d" % i] - p["fr%d" % i] / 2.45))
    B = (p["Bre"] + 1j * p["Bim"]) if i == 1 else (p["B2re"] + 1j * p["B2im"])
    ff = d["ff"]
    E1, E2 = crm.fields(p, ff)
    Rm = d["E2"] / d["E1"]
    dph = np.degrees(np.angle(E2 / E1 / Rm))
    par = d["m"]["params"]
    print("%-16s %gx%g@%g СКО %.4f, ош. фазы макс %.0f | f1 %.3f f2 %.3f X0 %.1f | K %.2f%+.2fj (|K| %.2f, %4.0f гр) fr %.3f Qr %.1f B %.2f%+.2fj | K*g(2,45) %.2f%+.2fj" % (
        tag, par["am"], par.get("amy") or par["am"], par["gm"], info["rms_s"], np.abs(dph).max(), p["f1"], p["f2"], p["X0"],
        K.real, K.imag, abs(K), np.degrees(np.angle(K)), p["fr%d" % i], p["Qr%d" % i], B.real, B.imag, (K * g).real, (K * g).imag))
    out[tag] = p
try:
    old = json.load(open("fit_loop.json"))
except Exception:
    old = {}
old.update(out)
json.dump(old, open("fit_loop.json", "w"), indent=1)
