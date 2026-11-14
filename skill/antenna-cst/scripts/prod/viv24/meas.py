# -*- coding: utf-8 -*-
"""Измерение (Планар S50444, 17.09.2026): 2.4ГГц.s1p (S11 дБ/угол, 1,4-3,4 ГГц, 4001 точка) и Trace01.csv (КСВН).
Полосы по КСВН <= 2 и <= 1,5 (непрерывная полоса вокруг 2,4 ГГц и все участки), минимум, значения в точках.
  meas.py -> res\\meas.json, res\\meas.npz"""
import json
from pathlib import Path

import numpy as np

M = Path(r"C:\WORK\prod\viv24\in\meas")
OUT = Path(r"C:\WORK\prod\viv24\res")


def read_s1p(p):
    f, s = [], []
    unit, fmt = "HZ", "DB"
    for ln in open(p, encoding="utf-8", errors="replace"):
        t = ln.strip()
        if not t or t.startswith("!"):
            continue
        if t.startswith("#"):
            w = t[1:].upper().split(); unit, fmt = w[0], w[2]; continue
        a = [float(v) for v in t.split()]
        f.append(a[0])
        if fmt == "DB":
            s.append(10 ** (a[1] / 20) * np.exp(1j * np.radians(a[2])))
        elif fmt == "MA":
            s.append(a[1] * np.exp(1j * np.radians(a[2])))
        else:
            s.append(a[1] + 1j * a[2])
    k = {"HZ": 1e-9, "KHZ": 1e-6, "MHZ": 1e-3, "GHZ": 1.0}[unit]
    return np.array(f) * k, np.array(s)


def vswr(s):
    g = np.abs(s); return (1 + g) / (1 - np.minimum(g, 0.9999))


def bands(f, v, lim):
    """Все участки, где v <= lim: [(f1, f2)] с линейной интерполяцией границ."""
    ok = v <= lim; res = []
    i = 0; n = len(f)
    while i < n:
        if ok[i]:
            j = i
            while j + 1 < n and ok[j + 1]:
                j += 1
            f1 = f[i] if i == 0 else f[i - 1] + (lim - v[i - 1]) * (f[i] - f[i - 1]) / (v[i] - v[i - 1])
            f2 = f[j] if j == n - 1 else f[j] + (lim - v[j]) * (f[j + 1] - f[j]) / (v[j + 1] - v[j])
            res.append((float(f1), float(f2), i == 0, j == n - 1))
            i = j + 1
        else:
            i += 1
    return res


def band_around(f, v, lim, f0=2.4):
    for b in bands(f, v, lim):
        if b[0] <= f0 <= b[1]:
            return b
    return None


if __name__ == "__main__":
    f, s = read_s1p(M / "2.4ГГц.s1p")
    v = vswr(s)
    c = np.loadtxt(M / "Trace01.csv", delimiter=",", comments="!", encoding="utf-8-sig")
    fc, vc = c[:, 0] * 1e-9, c[:, 1]
    print("s1p: %d точек %.3f-%.3f ГГц; csv: %d точек" % (len(f), f[0], f[-1], len(fc)))
    print("расхождение КСВН s1p и csv: макс %.4f" % np.max(np.abs(np.interp(fc, f, v) - vc)))
    res = dict(f1=float(f[0]), f2=float(f[-1]), n=len(f))
    for lim in (2.0, 1.5):
        b = band_around(f, v, lim)
        res["band_%g" % lim] = b
        res["bands_%g" % lim] = bands(f, v, lim)
        print("КСВН <= %g: вокруг 2,4: %s; все участки: %s" % (lim, b, [(round(x[0], 4), round(x[1], 4)) for x in bands(f, v, lim)]))
    for (a, b_) in ((2.3, 2.5), (2.4, 2.4835), (2.0, 3.0), (2.1, 2.9)):
        m = (f >= a - 1e-9) & (f <= b_ + 1e-9)
        res["max_%g_%g" % (a, b_)] = float(v[m].max()); res["min_%g_%g" % (a, b_)] = float(v[m].min())
        print("КСВН в %.4g-%.4g: %.3f...%.3f" % (a, b_, v[m].min(), v[m].max()))
    i = np.argmin(v); res["vmin"] = float(v[i]); res["fvmin"] = float(f[i])
    print("минимум КСВН %.3f на %.4f ГГц" % (v[i], f[i]))
    for f0 in (1.4, 1.6, 1.8, 2.0, 2.2, 2.3, 2.4, 2.45, 2.5, 2.6, 2.8, 3.0, 3.13, 3.2, 3.4):
        k = np.argmin(abs(f - f0)); res["v_%g" % f0] = float(v[k])
        print("  %.2f ГГц: КСВН %.3f, S11 %.1f дБ" % (f0, v[k], 20 * np.log10(abs(s[k]))))
    # пик выше полосы
    m = (f > 2.9) & (f < 3.4); k = np.argmax(v[m]); res["peak_hi"] = (float(f[m][k]), float(v[m][k]))
    m = (f > 1.6) & (f < 2.0); k = np.argmax(v[m]); res["peak_lo"] = (float(f[m][k]), float(v[m][k]))
    print("пики: %s, %s" % (res["peak_lo"], res["peak_hi"]))
    OUT.mkdir(exist_ok=True)
    json.dump(res, open(OUT / "meas.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    np.savez(OUT / "meas.npz", f=f, s11=s, vswr=v)
