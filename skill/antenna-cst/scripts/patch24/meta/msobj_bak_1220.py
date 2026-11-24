# -*- coding: utf-8 -*-
"""Целевые функции подбора метаповерхностей (по data.npz и metrics.json готового варианта).
Режимы:
  bw   - МП-1 «широкополосная»: правая КП и согласование во всей полосе 2,40-2,50, шире полосы КЭ и K_стU
  lhcp - МП-3 «поляризационная»: ЛЕВАЯ КП в полосе 2,40-2,50 при приемлемом согласовании
  lp   - МП-3, запасной вариант: линейная поляризация (|КЭ| мал) в полосе
  dir  - МП-2 «направленная»: наибольшее реализованное усиление правой КП при сохранении КП и согласования
Все J меньше - лучше."""
import json
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\patch24\meta")
B0, B1 = 2.40, 2.50


def load(tag):
    d = ROOT / "runs" / tag
    z = np.load(d / "data.npz")
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    f, s11 = z["f"], z["s11"]
    g = np.abs(s11)
    k = (1 + g) / (1 - np.minimum(g, 0.999))
    fa = z["probe_0_0_f"]
    axis = z["probe_0_0_r"]
    cmin = cmax = None
    for kk in z.files:
        if kk.startswith("probe_45_") and kk.endswith("_r"):
            r = np.interp(fa, z[kk[:-2] + "_f"], z[kk])
            cmin = r if cmin is None else np.minimum(cmin, r)
            cmax = r if cmax is None else np.maximum(cmax, r)
    cmin = np.minimum(cmin, axis)
    cmax = np.maximum(cmax, axis)
    return dict(f=f, k=k, fa=fa, axis=axis, cmin=cmin, cmax=cmax, m=m,
                GR={float(q): v for q, v in m["grhcp_bs_dbi"].items()}, DR={float(q): v for q, v in m["D_R_dbi"].items()})


def band_width(x, ok, fc=2.45):
    """Ширина связной полосы, где ok, вокруг fc (0, если в fc условие не выполнено)."""
    i0 = int(np.argmin(np.abs(x - fc)))
    if not ok[i0]:
        return 0.0, None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(x) - 1 and ok[hi + 1]:
        hi += 1
    return float(x[hi] - x[lo]), (float(x[lo]), float(x[hi]))


def inband(x, y, b0=B0, b1=B1):
    s = (x >= b0 - 1e-9) & (x <= b1 + 1e-9)
    return y[s]


def gl(d, key, q):
    v = d[key]
    return float(np.interp(q, sorted(v), [v[t] for t in sorted(v)]))


def evaluate(mode, d, W=None):
    """Возвращает (J, сводка-словарь)."""
    W = dict(dict(wK=3.0, wE=2.0, wC=1.0, wB=1.0, wD=0.15, wG=0.5), **(W or {}))
    f, k, fa = d["f"], d["k"], d["fa"]
    Kmax = float(inband(f, k).max())
    s = dict(Kmax=Kmax)
    if mode == "bw":
        Ea = float(inband(fa, d["axis"]).min())
        Ec = float(inband(fa, d["cmin"]).min())
        wE, bE = band_width(fa, d["axis"] >= 0.7)
        wK, bK = band_width(f, k <= 1.4)
        D = d["DR"].get(2.45, 7.5)
        J = (W["wK"] * max(0, Kmax - 1.4) + W["wE"] * max(0, 0.75 - Ea) + W["wC"] * max(0, 0.6 - Ec)
             - W["wB"] * min(wE, 0.30) - 0.5 * W["wB"] * min(wK, 0.40) - W["wD"] * (D - 7.5))
        s.update(Eax_min=Ea, Econe_min=Ec, E07=bE, K14=bK, D=D)
    elif mode == "lhcp":
        Ea = float(-inband(fa, d["axis"]).max())          # для левой: худшее = наибольшее (ближе к правой)
        Ec = float(-inband(fa, d["cmax"]).max())
        wE, bE = band_width(fa, -d["axis"] >= 0.7)
        J = (W["wK"] * max(0, Kmax - 1.5) + W["wE"] * max(0, 0.75 - Ea) + 0.5 * W["wC"] * max(0, 0.5 - Ec)
             - W["wB"] * min(wE, 0.25))
        s.update(Eax_min_L=Ea, Econe_min_L=Ec, E07L=bE)
    elif mode == "lp":
        Ea = float(np.abs(inband(fa, d["axis"])).max())
        J = W["wK"] * max(0, Kmax - 1.5) + W["wE"] * Ea
        s.update(absE_max=Ea)
    elif mode == "tune":
        fc = float(W.get("fc", 2.20))
        b0, b1 = fc - 0.03, fc + 0.03
        Kmax = float(inband(f, k, b0, b1).max())
        Ea = float(inband(fa, d["axis"], b0, b1).min())
        wE, bE = band_width(fa, d["axis"] >= 0.7, fc)
        wK, bK = band_width(f, k <= 1.4, fc)
        G = float(np.interp(fc, sorted(d["GR"]), [d["GR"][q] for q in sorted(d["GR"])]))
        J = (W["wK"] * max(0, Kmax - 1.4) + W["wE"] * max(0, 0.75 - Ea) - W["wB"] * min(wE, 0.15)
             - 0.5 * W["wB"] * min(wK, 0.25) - W["wG"] * (G - 5.0))
        s.update(Kmax=Kmax, Eax_min=Ea, E07=bE, K14=bK, G_fc=G, fc=fc)
    elif mode == "dir":
        Ea = float(inband(fa, d["axis"]).min())
        G = float(np.mean([d["GR"][q] for q in (2.4, 2.45, 2.5) if q in d["GR"]]))
        D = d["DR"].get(2.45, 7.5)
        J = (-W["wG"] * (G - 7.0) + W["wE"] * max(0, 0.7 - Ea) + W["wK"] * max(0, Kmax - 1.6))
        s.update(Eax_min=Ea, G_mean=G, D=D)
    else:
        raise ValueError(mode)
    s["J"] = float(J)
    return float(J), s
