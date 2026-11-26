# -*- coding: utf-8 -*-
"""Прогноз по модели: K_стU(f) и КЭ(f) при заданных сдвигах мод (нижняя плата) и одинаковом по диагоналям паразитном элементе."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KC_")
from cmt2 import Dm, rho, ke
from cmt3 import fit_patch, gam, fit_joint
F = np.arange(2.15, 2.9001, 0.001)

def band(f, ok, fc=2.45):
    i0 = int(np.argmin(abs(f - fc)))
    if not ok[i0]:
        return 0.0, None
    a = b = i0
    while a > 0 and ok[a - 1]: a -= 1
    while b < len(f) - 1 and ok[b + 1]: b += 1
    return (f[b] - f[a]) * 1e3, (f[a], f[b])

def perf(pb, zp, q):
    g = gam(F, pb, q, zp); k = (1 + g) / (1 - g)
    e = ke(rho(F, pb, q))
    w14, b14 = band(F, k <= 1.4); w2, b2 = band(F, k <= 2.0); wE, bE = band(F, e >= 0.7)
    sel = (F >= 2.4) & (F <= 2.5)
    return dict(w14=w14, b14=b14, w2=w2, wE=wE, bE=bE, kmax=k[sel].max(), e245=float(np.interp(2.45, F, e)), emin=float(e[(F >= 2.42) & (F <= 2.48)].min()), k=k, e=e)

def line(p):
    fb = lambda b: "%.3f-%.3f" % b if b else "-"
    return "K14 %3.0f (%s) K2 %3.0f Kmax %.2f | КЭ245 %.2f, мин 2,42-2,48 %.2f, полоса %3.0f (%s)" % (p["w14"], fb(p["b14"]), p["w2"], p["kmax"], p["e245"], p["emin"], p["wE"], fb(p["bE"]))

if __name__ == "__main__":
    pb, zp, _, _ = fit_patch()
    print("патч, модель:", line(perf(pb, zp, {})))
    for tag in ("K1_a25_g24", "Q1_a24_g28", "TQ_a24g36c0"):
        q, z, eS, eR = fit_joint(pb, zp, tag)
        print(tag, "модель:", line(perf(pb, z, q)))
        if tag == "K1_a25_g24":
            qK, zK = q, z
    # сетка сдвигов мод при кольце как в K1_a25_g24
    print("\nкольцо как в K1_a25_g24 (C %.2f%+.2fj, fr %.3f, Qr %.1f); перебор сдвигов мод нижней платой:" % (qK["C"].real, qK["C"].imag, qK["fr"], qK["Qr"]))
    res = []
    for d1 in np.arange(-0.16, 0.021, 0.01):
        for d2 in np.arange(-0.12, 0.061, 0.01):
            q = dict(qK, d1=d1, d2=d2)
            p = perf(pb, zK, q)
            res.append((d1, d2, p))
    ok = [r for r in res if r[2]["e245"] >= 0.80 and r[2]["wE"] >= 65 and r[2]["kmax"] <= 1.32]
    for d1, d2, p in sorted(ok, key=lambda r: -r[2]["w14"])[:12]:
        print("  d1 %+4.0f d2 %+4.0f: %s" % (d1 * 1e3, d2 * 1e3, line(p)))
    print("  без требования к Kmax:")
    ok = [r for r in res if r[2]["e245"] >= 0.85 and r[2]["wE"] >= 70]
    for d1, d2, p in sorted(ok, key=lambda r: -r[2]["w14"])[:8]:
        print("  d1 %+4.0f d2 %+4.0f: %s" % (d1 * 1e3, d2 * 1e3, line(p)))
