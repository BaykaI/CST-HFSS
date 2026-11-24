# -*- coding: utf-8 -*-
"""Дополнение к проверке 3: совокупные отклонения стека, сверка для прокладки eps 2,4 по минимуму излучения E-канала."""
import json
import math
import sys
import time
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
import lib
from swfast import nfun_of, f_blind_rl, th_blind_rl, n_tm0, C

t0 = time.time()
ROOT = Path(r"C:\WORK\starlink_mini\cst\runs")
P = json.load(open(r"C:\WORK\starlink_mini\cst\results\best4.json", encoding="utf-8"))["P"]


def stack(P, glue=0.0, eg=3.0):
    if glue > 0:
        return [(P["eps_d"], P["t_d"]), (eg, glue), (P["eps_f"], P["t_f"]), (eg, glue), (P["eps_h"], P["t_a"]), (eg, glue),
                (P["eps_f"], P["t_f"]), (eg, glue), (P["eps_h"], P["t_rs"]), (eg, glue), (P["eps_r"], P["t_r"])]
    return [(P["eps_d"], P["t_d"]), (P["eps_f"], P["t_f"]), (P["eps_h"], P["t_a"]), (P["eps_f"], P["t_f"]), (P["eps_h"], P["t_rs"]), (P["eps_r"], P["t_r"])]


def rep(name, L, lat=12.3):
    nf = nfun_of(L)
    fb = f_blind_rl(lat, 55, nf)
    print("  %-70s n(14,5)=%.4f f_осл(55°)=%.2f ГГц запас %+.2f ГГц (%+.1f %%); угол ослепления на 14,5 ГГц %.1f°; на 14,0 ГГц %.1f°" % (
        name, nf(14.5), fb, fb - 14.5, 100 * (fb - 14.5) / 14.5, th_blind_rl(lat, 14.5, nf), th_blind_rl(lat, 14.0, nf)))
    return fb


print("сверка быстрого расчёта: best4 n(14,5) = %.4f (ожидается 1,0689)" % n_tm0(14.5, stack(P)))
print("Совокупные отклонения стека best4 (шаг 12,3):")
rep("как в модели", stack(P))
rep("клей 5 x 0,075 (eps 3,0)", stack(P, 0.075))
Q = dict(P); Q["eps_h"] = 1.45; Q["eps_d"] = 1.45
rep("eps прокладки и сот 1,45 + клей", stack(Q, 0.075))
Q = dict(P); Q["t_r"] = 1.0
rep("обтекатель 1,0 + клей", stack(Q, 0.075))
Q = dict(P); Q["t_r"] = 1.0; Q["eps_h"] = 1.45; Q["eps_d"] = 1.45
rep("обтекатель 1,0 + eps 1,45 + клей", stack(Q, 0.075))
Q = dict(P); Q["eps_h"] = 1.25; Q["eps_d"] = 1.25
rep("eps 1,25, без клея", stack(Q))
Q = dict(P); Q["eps_h"] = 1.0; Q["eps_d"] = 1.0
rep("воздух вместо прокладки и сот (предел), обтекатель 0,5 eps 3", stack(Q))
Q = dict(P); Q["eps_h"] = 1.0; Q["eps_d"] = 1.0; Q["t_r"] = 0.0001
rep("только плёнки 2 x 0,05 (обтекателя нет)", stack(Q))
print("То же для шага 11,5:")
rep("как в модели", stack(P), 11.5)
Q = dict(P); Q["t_r"] = 1.0; Q["eps_h"] = 1.45; Q["eps_d"] = 1.45
rep("обтекатель 1,0 + eps 1,45 + клей", stack(Q, 0.075), 11.5)
Q = dict(P); Q["eps_d"] = 2.4; Q["t_d"] = 0.8; Q["t_a"] = 1.35; Q["t_r"] = 1.5
rep("номинал патента (прокладка 0,8 eps 2,4; зазор 1,35; обтекатель 1,5)", stack(Q), 11.5)
rep("номинал патента + клей", stack(Q, 0.075), 11.5)
rep("номинал патента + клей, шаг 12,3", stack(Q, 0.075), 12.3)

print()
print("Сверка по готовым расчётам 55°, phi = 90 (или 30): минимум излучённой мощности E-канала и максимум потерь выше 13,6 ГГц")
for tag in ("s4_t55_p090", "pq_e135", "pq_r05e135", "pq_r05", "pq_trs15", "s3_t55_p090", "s3_t55_p030", "pk_a", "sc_t55_p030", "sc_t45_p030", "sc_t60_p030", "sc_t55_p090", "s2_t55_p030"):
    d = ROOT / tag
    if not (d / "data.npz").exists():
        print("  %-12s нет данных" % tag)
        continue
    Pm = json.load(open(d / "metrics.json", encoding="utf-8"))["params"]
    z = np.load(d / "data.npz")
    f = z["f"]
    four = "S31_11" in z.files
    L = stack(Pm)
    nf = nfun_of(L)
    try:
        fb = f_blind_rl(12.3, Pm["theta"], nf)
    except Exception:
        fb = float("nan")
    if four:
        f, S, T = lib.load(tag)
        res = []
        for nm, v in (("A", lib.VA), ("B", lib.VB)):
            b = np.einsum("fij,j->fi", S, v); t = np.einsum("fmj,j->fm", T, v)
            refl = (np.abs(b) ** 2).sum(axis=1); rad = (np.abs(t) ** 2).sum(axis=1)
            res.append((nm, refl, rad, 1 - refl - rad))
    else:
        S = np.array([[z["S%d1_%d1" % (i + 1, j + 1)] for j in range(2)] for i in range(2)]).transpose(2, 0, 1)
        T = np.array([[z["SZmax%d_%d1" % (m, j + 1)] for j in range(2)] for m in (1, 2)]).transpose(2, 0, 1)
        res = []
        for nm, j in (("A", 0), ("B", 1)):
            refl = (np.abs(S[:, :, j]) ** 2).sum(axis=1); rad = (np.abs(T[:, :, j]) ** 2).sum(axis=1)
            res.append((nm, refl, rad, 1 - refl - rad))
    sel = (f >= 13.6) & (f <= 15.4)
    s = "  %-12s th=%2.0f ph=%3.0f eps_d %.2f t_d %.2f t_a %.2f t_r %.1f%s | TM0: %.2f ГГц |" % (
        tag, Pm["theta"], Pm["phi"], Pm["eps_d"], Pm["t_d"], Pm["t_a"], Pm["t_r"], (" шайба" if Pm.get("pkm") is not None else ""), fb)
    for nm, refl, rad, loss in res:
        i = np.where(sel)[0][np.argmin(rad[sel])]
        j = np.where(sel)[0][np.argmax(loss[sel])]
        s += " канал %s: мин. излуч. %.2f на %.3f, макс. потерь %.2f на %.3f |" % (nm, rad[i], f[i], loss[j], f[j])
    print(s)
print("время %.1f с" % (time.time() - t0))
