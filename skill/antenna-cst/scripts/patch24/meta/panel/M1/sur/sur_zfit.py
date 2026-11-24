# -*- coding: utf-8 -*-
"""Импеданс у земли (кабель снят, deemb.py) по двум модам с fu, Qu, fv, Qv из поляризационной подгонки:
  Za(f) = R0 + j(X0 + Ls*(f - 2.45)) + Ru/(1 + jQu xu) + Rv/(1 + jQv xv),  x = f/f0 - f0/f
Подгонка Ru, Rv (комплексные, общий вид связи штыря с модой), R0, X0, Ls по 2,15-2,75 ГГц.
Проверка: полоса K_стU<=1,4 модели против CST. Вывод sur_zfit.json."""
import json
import os
import sys

import numpy as np
from scipy.optimize import least_squares

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
from deemb import load, deembed  # noqa: E402

D = json.load(open(os.path.join(HERE, "sur_data.json"), encoding="utf-8"))


def zmodel(f, p, fu, qu, fv, qv):
    ru, rv, r0, x0, ls, au, av = p
    xu = f / fu - fu / f
    xv = f / fv - fv / f
    return (r0 + 1j * (x0 + ls * (f - 2.45)) + ru * np.exp(1j * au) / (1 + 1j * qu * xu)
            + rv * np.exp(1j * av) / (1 + 1j * qv * xv))


def kband(f, z, lim=1.4, fc=2.45):
    g = np.abs((z - 50) / (z + 50))
    k = (1 + g) / (1 - np.minimum(g, 0.999))
    i0 = int(np.argmin(np.abs(f - fc)))
    ok = k <= lim
    if not ok[i0]:
        return None, k
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(f) - 1 and ok[hi + 1]:
        hi += 1
    return (float(f[lo]), float(f[hi])), k


def fit_one(r):
    d = load(r["tag"])
    f, s = d["f"], d["s11"]
    za = deembed(f, s)
    sel = (f >= 2.15) & (f <= 2.75)
    ff, zz = f[sel], za[sel]
    args = (r["fu"], r["Qu"], r["fv"], r["Qv"])

    def res(p):
        e = (zmodel(ff, p, *args) - zz) / 50.0
        return np.concatenate([e.real, e.imag])
    best = None
    for au in (-0.5, 0.0, 0.5):
        for x0 in (-20.0, 0.0, 20.0):
            p0 = [40, 40, 5, x0, 50, au, au]
            rr = least_squares(res, p0, bounds=([0, 0, -50, -200, -500, -np.pi, -np.pi], [400, 400, 100, 200, 800, np.pi, np.pi]))
            if best is None or rr.cost < best.cost:
                best = rr
    p = best.x
    zm = zmodel(f, p, *args)
    bm, _ = kband(f, zm)
    bd, _ = kband(f, za)
    rms = float(np.sqrt(np.mean(np.abs(zmodel(ff, p, *args) - zz) ** 2)))
    return dict(tag=r["tag"], p=[float(v) for v in p], rms=rms, Kband_model=bm, Kband_cst=bd)


if __name__ == "__main__":
    out = []
    for r in D:
        if "fu" not in r or r.get("res2", 9) > 0.1:
            continue
        o = fit_one(r)
        out.append(o)
        fmt = lambda b: "-" if not b else "%.3f-%.3f(%3d)" % (b[0], b[1], round(1000 * (b[1] - b[0])))
        p = o["p"]
        print("%-18s Ru %5.1f/%+4.0f Rv %5.1f/%+4.0f R0 %5.1f X0 %+6.1f Ls %+6.1f | СКО %4.1f Ом | K<=1,4 модель %-18s CST %-18s" % (
            o["tag"], p[0], np.degrees(p[5]), p[1], np.degrees(p[6]), p[2], p[3], p[4], o["rms"], fmt(o["Kband_model"]),
            fmt(o["Kband_cst"])))
    json.dump(out, open(os.path.join(HERE, "sur_zfit.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
