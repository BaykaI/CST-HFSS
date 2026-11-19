# -*- coding: utf-8 -*-
"""Быстрая сводка прогона: КСВН в полосе, минимумы, Zвх, КУ и ширина ДН.  lpda_post.py tag [tag ...]"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\Users\koste\HFSS\LPDA_X")
F1, F2 = 8.75, 11.25


def load(tag):
    j = json.load(open(ROOT / "res" / tag / "s11.json"))
    f = np.array(j["f"]); s = np.array(j["re"]) + 1j * np.array(j["im"])
    g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999999))
    return j, f, s, v


def span(f, v, th):
    sel = (f >= F1) & (f <= F2)
    i0 = int(np.argmin(np.where(sel, v, 99)))
    if v[i0] > th:
        return None
    a = b = i0
    while a > 0 and v[a - 1] <= th:
        a -= 1
    while b < len(f) - 1 and v[b + 1] <= th:
        b += 1
    return f[a], f[b]


def bw(th, y, lvl=-3.0):
    im = int(np.argmax(y)); out = []
    for dirn in (-1, 1):
        i = im
        while 0 <= i + dirn < len(y) and y[i + dirn] > y.max() + lvl:
            i += dirn
        j = i + dirn
        if not 0 <= j < len(y):
            return None
        a, b = y[i] - y.max() - lvl, y[j] - y.max() - lvl
        out.append(th[i] + (th[j] - th[i]) * a / (a - b))
    return out[1] - out[0]


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        j, f, s, v = load(tag)
        sel = (f >= F1) & (f <= F2)
        z = 50 * (1 + s) / (1 - s)
        mins = [(f[i], v[i]) for i in range(1, len(f) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1] and v[i] < 2]
        print("==", tag, "%.0f c" % j.get("time_s", 0))
        print("  КСВН в 8,75-11,25: max %.3f (на %.3f ГГц), min %.3f; края %.3f / %.3f" % (
            v[sel].max(), f[sel][np.argmax(v[sel])], v[sel].min(), np.interp(F1, f, v), np.interp(F2, f, v)))
        b = span(f, v, 1.4)
        print("  полоса КСВН<=1,4:", "нет" if not b else "%.3f-%.3f ГГц (%.1f %%)" % (b[0], b[1], 200 * (b[1] - b[0]) / (b[0] + b[1])))
        print("  минимумы:", ", ".join("%.2f (%.2f)" % m for m in mins))
        for fq in (7.5, 8.0, 8.75, 9.375, 10, 10.625, 11.25, 12, 12.5):
            zz = np.interp(fq, f, z.real) + 1j * np.interp(fq, f, z.imag)
            print("   %.3f ГГц Z = %5.1f %+5.1fj  КСВН %.2f" % (fq, zz.real, zz.imag, np.interp(fq, f, v)))
        p = ROOT / "res" / tag / "ff.json"
        if p.exists():
            ff = json.load(open(p))
            for fq, r in ff.items():
                th = np.array(r["th"]); e, hh = np.array(r["phi0"]), np.array(r["phi90"])
                i0 = int(np.argmin(abs(th))); i180 = int(np.argmin(abs(abs(th) - 180)))
                print("   %s ГГц: КУ %.2f дБи (по оси %.2f), КЗД %.1f дБ, 2θ E %.0f° H %.0f°" % (
                    fq, max(e.max(), hh.max()), e[i0], e[i0] - e[i180], bw(th, e) or -1, bw(th, hh) or -1))
