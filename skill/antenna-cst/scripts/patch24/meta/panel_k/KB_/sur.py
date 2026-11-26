# -*- coding: utf-8 -*-
"""Местная модель (суррогат) вокруг K8_base по расчётам серии K8 с изменением одного параметра:
S11(f) комплексный и КЭ(f) на оси: база + сумма по параметрам одномерных поправок (квадратичных, если есть обе стороны).
Параметры: L (длина петли), lg (высота петли), rg (высота кольца, петля сдвигается вместе), ra (сторона кольца),
la (сторона колец решётки), W (ширина петли)."""
import json, sys
from pathlib import Path
import numpy as np
RUNS = Path(r"C:\WORK\patch24\meta\runs")
BASE = dict(L=34.9, lg=32.6, rg=21.8, ra=25.0, la=12.4, W=8.8)
VAR = {"K8_L335": ("L", 33.5), "K8_L36": ("L", 36.0), "K8_lg286": ("lg", 28.6), "K8_lg376": ("lg", 37.6),
       "K8_rg198": ("rg", 19.8), "K8_rg238": ("rg", 23.8), "K8_r24": ("ra", 24.0), "K8_r26": ("ra", 26.0),
       "K8_la118": ("la", 11.8), "K8_W11": ("W", 11.0)}
def load(tag):
    z = np.load(RUNS / tag / "data.npz")
    return z["f"], z["s11"], z["probe_0_0_f"], z["probe_0_0_r"]
def build():
    f, s0, fa, e0 = load("K8_base")
    terms = {}
    for tag, (p, v) in VAR.items():
        if not (RUNS / tag / "data.npz").exists(): continue
        f1, s1, fa1, e1 = load(tag)
        terms.setdefault(p, []).append((v - BASE[p], np.interp(f, f1, s1.real) + 1j * np.interp(f, f1, s1.imag) - s0, np.interp(fa, fa1, e1) - e0))
    return f, s0, fa, e0, terms
def predict(M, P):
    f, s0, fa, e0, terms = M
    s, e = s0.copy(), e0.copy()
    for p, lst in terms.items():
        x = P.get(p, BASE[p]) - BASE[p]
        if abs(x) < 1e-12: continue
        if len(lst) == 1:
            dx, ds, de = lst[0]; s = s + ds * x / dx; e = e + de * x / dx
        else:
            (x1, s1, e1), (x2, s2, e2) = lst[0], lst[1]
            # парабола через 0, (x1, d1), (x2, d2)
            a = (s2 / x2 - s1 / x1) / (x2 - x1); b = s1 / x1 - a * x1; s = s + a * x * x + b * x
            a = (e2 / x2 - e1 / x1) / (x2 - x1); b = e1 / x1 - a * x1; e = e + a * x * x + b * x
    return f, s, fa, e
def band(x, ok, fc=2.45):
    i0 = int(np.argmin(abs(x - fc)))
    if not ok[i0]: return None
    a = b = i0
    while a > 0 and ok[a - 1]: a -= 1
    while b < len(x) - 1 and ok[b + 1]: b += 1
    return float(x[a]), float(x[b])
def summ(f, s, fa, e):
    g = np.abs(s); k = (1 + g) / (1 - np.minimum(g, 0.999))
    b14, b20, be = band(f, k <= 1.4), band(f, k <= 2.0), band(fa, e >= 0.7)
    sel = (f >= 2.4) & (f <= 2.5); hs = (f >= 2.5) & (f <= 2.66)
    return dict(w14=(b14[1] - b14[0]) * 1e3 if b14 else 0, b14=b14, w20=(b20[1] - b20[0]) * 1e3 if b20 else 0, kmax=float(k[sel].max()), hump=float(k[hs].max()),
                we=(be[1] - be[0]) * 1e3 if be else 0, be=be, e245=float(np.interp(2.45, fa, e)), e240=float(np.interp(2.40, fa, e)), e250=float(np.interp(2.50, fa, e)),
                emin=float(e[(fa >= 2.41) & (fa <= 2.49)].min()))
def fmt(d):
    fb = lambda b: ("%.3f-%.3f" % b) if b else "-"
    return "K1,4 %s (%3.0f) K2 %3.0f Kmax %.2f горб %.2f | КЭ 2,40/2,45/2,50 %.2f/%.2f/%.2f мин(2,41-2,49) %.2f полоса %s (%3.0f)" % (
        fb(d["b14"]), d["w14"], d["w20"], d["kmax"], d["hump"], d["e240"], d["e245"], d["e250"], d["emin"], fb(d["be"]), d["we"])
if __name__ == "__main__":
    M = build()
    print("есть параметры:", {p: [round(x[0], 2) for x in l] for p, l in M[4].items()})
    print("база      ", fmt(summ(*predict(M, {}))))
    if len(sys.argv) > 1:
        for a in sys.argv[1:]:
            P = dict(kv.split("=") for kv in a.split(",")); P = {k: float(v) for k, v in P.items()}
            print(a, "|", fmt(summ(*predict(M, P))))
