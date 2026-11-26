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
    out = dict(f=f, k=k, fa=fa, axis=axis, cmin=cmin, cmax=cmax, m=m,
               GR={float(q): v for q, v in m["grhcp_bs_dbi"].items()}, DR={float(q): v for q, v in m["D_R_dbi"].items()})
    if "grz" in z.files and "ff_freqs" in z.files:            # полное реализованное усиление в зените (линейное)
        out["GT"] = {float(q): float(10 * np.log10(max(g, 1e-9))) for q, g in zip(z["ff_freqs"], z["grz"])}
    return out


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
    elif mode in ("bw2", "dir2", "lp2", "bw3", "lp3", "dir3", "lp4", "lh1", "kbw"):
        return evaluate2(mode, d, W)
    else:
        raise ValueError(mode)
    s["J"] = float(J)
    return float(J), s


# ---------------- совокупные критерии (24.11, 12:20): свойство МП без потери остальных характеристик патча -------------
# Патч без МП (сверхмелкая сетка): K_стU <= 1,4 в 2,380-2,611 (231 МГц), КЭ >= 0,7 на оси 2,422-2,491 (70 МГц),
# КЭ >= 0,6 в конусе 45° 30 МГц, K_стU макс. в 2,40-2,50 1,29, G_R 6,6/7,05/6,97 дБи, минимум K_стU на 2,522.
PATCH = dict(wK=0.231, wE=0.070, wC=0.030, G=7.0)


def kminima(f, k, lo=2.25, hi=2.70, kmax=1.6):
    """Локальные минимумы K_стU (частота, значение) в [lo, hi] ниже kmax."""
    out = []
    for i in range(1, len(f) - 1):
        if lo <= f[i] <= hi and k[i] <= k[i - 1] and k[i] < k[i + 1] and k[i] < kmax:
            out.append((float(f[i]), float(k[i])))
    return out


def min_out_penalty(f, k, b0=B0, b1=B1):
    """Насколько (ГГц) самый глубокий минимум K_стU вблизи полосы лежит вне 2,40-2,50, и есть ли минимум в полосе."""
    mins = kminima(f, k)
    if not mins:
        return 0.1, mins
    fbest, _ = min(mins, key=lambda q: q[1])
    dist = max(0.0, b0 - fbest, fbest - b1)
    inside = any(b0 <= q[0] <= b1 for q in mins)
    return (dist if not inside else 0.5 * dist), mins


def joint_band(d, fc=2.45):
    """Связная полоса вокруг fc, где одновременно K_стU <= 1,4 и КЭ на оси >= 0,7."""
    fa = d["fa"]
    kk = np.interp(fa, d["f"], d["k"])
    return band_width(fa, (kk <= 1.4) & (d["axis"] >= 0.7), fc)


def evaluate2(mode, d, W=None):
    W = dict(W or {})
    f, k, fa, ax = d["f"], d["k"], d["fa"], d["axis"]
    Kmax = float(inband(f, k).max())
    wK, bK = band_width(f, k <= 1.4)
    dmin, mins = min_out_penalty(f, k)
    s = dict(Kmax=Kmax, K14=bK, wK=wK, kmin=";".join("%.3f/%.2f" % q for q in mins[:4]))
    if mode == "bw2":
        wE, bE = band_width(fa, ax >= 0.7)
        wC, bC = band_width(fa, d["cmin"] >= 0.6)
        wJ, bJ = joint_band(d)
        Ea = float(inband(fa, ax).min())
        J = (-min(wJ / PATCH["wE"], 2.5) - 0.8 * min(wK / PATCH["wK"], 1.3) - 0.3 * min(wC / PATCH["wC"], 2.0)
             + 4.0 * max(0.0, PATCH["wK"] - wK) / PATCH["wK"] + 3.0 * max(0.0, Kmax - 1.35)
             + 2.0 * max(0.0, 0.72 - Ea) + 1.0 * dmin / 0.05)
        s.update(wJ=wJ, J14=bJ, wE=wE, E07=bE, wC=wC, Eax_min=Ea)
    elif mode == "dir2":
        G = float(np.mean([gl(d, "GR", q) for q in (2.40, 2.45, 2.50)]))
        D = gl(d, "DR", 2.45)
        wE, bE = band_width(fa, ax >= 0.7)
        cE = 0.5 * (bE[0] + bE[1]) if bE else None
        sh = float(W.get("sh", 0.0))                       # поправка сетки: на грубой КП патча на 12-15 МГц ниже
        Ec = float(inband(fa, ax, 2.42 + sh, 2.48 + sh).min())
        J = (-(G - PATCH["G"]) + 4.0 * max(0.0, 0.72 - Ec) + 3.0 * max(0.0, 0.07 - wE) / 0.07
             + 3.0 * max(0.0, Kmax - 1.4) + (2.0 * max(0.0, abs(cE - 2.455 - sh) - 0.015) / 0.03 if cE else 2.0)
             + 0.5 * dmin / 0.05)
        s.update(G_mean=G, D245=D, wE=wE, E07=bE, Ecore_min=Ec)
    elif mode == "lp2":
        Eabs = float(np.abs(inband(fa, ax)).max())
        GT = d.get("GT") or {}
        Gt = float(np.mean([gl(d, "GT", q) for q in (2.40, 2.45, 2.50)])) if GT else 7.0
        J = (4.0 * max(0.0, Eabs - 0.2) + 1.5 * Eabs + 3.0 * max(0.0, Kmax - 1.35)
             + 1.5 * max(0.0, 0.15 - wK) / 0.15 - 0.3 * min(wK / PATCH["wK"], 1.2)
             + 0.5 * max(0.0, 6.6 - Gt) + 0.5 * dmin / 0.05)
        s.update(absE_max=Eabs, Gtot=Gt)
    elif mode == "bw3":
        # главное - совместная полоса (K_стU <= 1,4 и КЭ >= 0,7 сразу), рабочая полоса целиком внутри неё с запасом;
        # полоса K_стU <= 1,4 не уже 185 МГц, минимум K_стU в рабочей полосе
        wE, bE = band_width(fa, ax >= 0.7)
        wJ, bJ = joint_band(d)
        Ea = float(inband(fa, ax).min())
        lo = max(0.0, (bJ[0] if bJ else 2.5) - 2.395)
        hi = max(0.0, 2.505 - (bJ[1] if bJ else 2.4))
        J = (-min(wJ / PATCH["wE"], 2.6) - 0.5 * min(wK / PATCH["wK"], 1.0) + 8.0 * max(0.0, Kmax - 1.36)
             + 6.0 * max(0.0, 0.74 - Ea) + 20.0 * (lo + hi) + 2.0 * max(0.0, 0.185 - wK) / 0.185 + 1.0 * dmin / 0.05)
        s.update(wJ=wJ, J14=bJ, wE=wE, E07=bE, Eax_min=Ea)
    elif mode == "lp3":
        # линейная поляризация при согласовании не хуже K_стU 1,36 во всей рабочей полосе и минимуме внутри неё
        Eabs = float(np.abs(inband(fa, ax)).max())
        GT = d.get("GT") or {}
        Gt = float(np.mean([gl(d, "GT", q) for q in (2.40, 2.45, 2.50)])) if GT else 7.0
        J = (4.0 * Eabs + 8.0 * max(0.0, Kmax - 1.36) + 1.5 * max(0.0, 0.16 - wK) / 0.16
             + 0.5 * max(0.0, 6.6 - Gt) + 1.0 * dmin / 0.05)
        s.update(absE_max=Eabs, Gtot=Gt)
    elif mode == "lp4":
        # 25.11: «чтобы прям демонстрировали разные свойства»: чистая линейная поляризация (|КЭ| <= 0,1) при K_стU <= 1,4
        Eabs = float(np.abs(inband(fa, ax)).max())
        GT = d.get("GT") or {}
        Gt = float(np.mean([gl(d, "GT", q) for q in (2.40, 2.45, 2.50)])) if GT else 7.0
        J = (10.0 * Eabs + 6.0 * max(0.0, Kmax - 1.40) + 1.0 * max(0.0, 0.15 - wK) / 0.15
             + 0.5 * max(0.0, 6.6 - Gt) + 0.5 * dmin / 0.05)
        s.update(absE_max=Eabs, Gtot=Gt)
    elif mode == "lh1":
        # смена направления вращения: левая КП (КЭ на оси <= -0,7) в рабочей полосе при K_стU <= 1,4
        Emax = float(inband(fa, ax).max())                  # ближе всего к правой
        wE, bE = band_width(fa, ax <= -0.7)
        J = (6.0 * max(0.0, Emax + 0.7) + 2.0 * Emax + 6.0 * max(0.0, Kmax - 1.40) - 3.0 * min(wE, 0.12)
             + 0.5 * dmin / 0.05)
        s.update(Eax_max=Emax, wEL=wE, E07L=bE)
    elif mode == "dir3":
        # наибольшее усиление правой КП при КП и согласовании как у патча (КЭ >= 0,7 в 2,42-2,48, K_стU <= 1,4)
        G = float(np.mean([gl(d, "GR", q) for q in (2.40, 2.45, 2.50)]))
        D = gl(d, "DR", 2.45)
        wE, bE = band_width(fa, ax >= 0.7)
        cE = 0.5 * (bE[0] + bE[1]) if bE else None
        Ec = float(inband(fa, ax, 2.42, 2.48).min())
        J = (-2.0 * (G - PATCH["G"]) + 5.0 * max(0.0, 0.70 - Ec) + 2.0 * max(0.0, 0.06 - wE) / 0.06
             + 5.0 * max(0.0, Kmax - 1.40) + (1.5 * max(0.0, abs(cE - 2.455) - 0.02) / 0.03 if cE else 1.5)
             + 0.5 * dmin / 0.05)
        s.update(G_mean=G, D245=D, wE=wE, E07=bE, Ecore_min=Ec)
    elif mode == "kbw":
        # 25.11 10:25, пользователь: «первая должна давать шире полосу по КСВН». Главное - ширина связной полосы
        # K_стU <= 1,4 вокруг f0 (у патча 231 МГц) и K_стU <= 2 (375 МГц); рабочая полоса целиком внутри с K_стU <= 1,3;
        # КП патча сохранена (КЭ >= 0,7 на оси в 2,42-2,48, полоса КЭ не уже 60 МГц)
        w2, b2 = band_width(f, k <= 2.0)
        wE, bE = band_width(fa, ax >= 0.7)
        Ec = float(inband(fa, ax, 2.42, 2.48).min())
        G = float(np.mean([gl(d, "GR", q) for q in (2.40, 2.45, 2.50)]))
        wke = float(W.get("wE", 1.0))                       # вес требований к КП (0 - только согласование)
        J = (-wK / PATCH["wK"] - 0.3 * w2 / 0.375 + 6.0 * max(0.0, Kmax - 1.30)
             + wke * (5.0 * max(0.0, 0.70 - Ec) + 2.0 * max(0.0, 0.06 - wE) / 0.06) + 0.3 * max(0.0, PATCH["G"] - 0.3 - G))
        s.update(w2=w2, K2=b2, wE=wE, E07=bE, Ecore_min=Ec, G_mean=G)
    else:
        raise ValueError(mode)
    s["J"] = float(J)
    return float(J), s
