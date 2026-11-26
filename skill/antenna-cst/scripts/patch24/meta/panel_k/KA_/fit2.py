# -*- coding: utf-8 -*-
"""Несимметричная подгонка: параметры патча и питания закреплены по симметричному варианту-основе, свободны только
параметры кольца по двум диагоналям. fit2.py <основа> тег..."""
import sys, json
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm
base = json.load(open("fit_symq.json"))[sys.argv[1]]
fix = {k: base[k] for k in ("tau", "a", "X0", "X1", "f1", "f2", "Q1", "Q2", "R1", "R2")}
if "--free" in sys.argv:
    for k in ("f1", "f2"):
        fix.pop(k)
out = {}
for tag in [t for t in sys.argv[2:] if not t.startswith("--")]:
    d = crm.load(tag)
    best = None
    for s1 in (1.0, 0.6, 1.4):
        for df in (0.0, -0.08, 0.08):
            x0 = dict(base, K1=base["K1"] * s1, K1i=base["K1i"] * s1, fr1=base["fr1"] + df, fr2=base["fr2"] - df)
            p, info = crm.fit(d, x0, fix, 1, bounds=dict(fr1=(2.4, 3.3), fr2=(2.4, 3.3), Qr1=(3, 40), Qr2=(3, 40),
                                                         Bre=(-4, 4), Bim=(-4, 4), B2re=(-4, 4), B2im=(-4, 4)))
            if best is None or info["cost"] < best[1]["cost"]:
                best = (p, info)
    p, info = best
    crm.report(d, p, info, 1)
    out[tag] = p
    g = lambda i: 1 / (1 + 1j * p["Qr%d" % i] * (2.45 / p["fr%d" % i] - p["fr%d" % i] / 2.45))
    kg1 = (p["K1"] + 1j * p["K1i"]) * g(1); kg2 = (p["K2"] + 1j * p["K2i"]) * g(2)
    print("   >> f1 %.3f f2 %.3f | d1: |K| %.2f fr %.3f Qr %.1f Kg(2,45) %.2f%+.2fj | d2: |K| %.2f fr %.3f Qr %.1f Kg %.2f%+.2fj" % (
        p["f1"], p["f2"], abs(p["K1"] + 1j * p["K1i"]), p["fr1"], p["Qr1"], kg1.real, kg1.imag,
        abs(p["K2"] + 1j * p["K2i"]), p["fr2"], p["Qr2"], kg2.real, kg2.imag))
try:
    old = json.load(open("fit_asym.json"))
except Exception:
    old = {}
old.update(out)
json.dump(old, open("fit_asym.json", "w"), indent=1)
