# -*- coding: utf-8 -*-
"""Сверка модели TM0 голого стека с резонансами в готовых расчётах ячейки при сканировании; чувствительность запаса."""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
import lib
from a5_sw import roots, tm_res, te_res, f_blind, C

ROOT = Path(r"C:\WORK\starlink_mini\cst\runs")


def stack(P, eps_sp=None):
    return [(P["eps_d"] if eps_sp is None else eps_sp, P["t_d"]), (P["eps_f"], P["t_f"]), (P["eps_h"], P["t_a"]),
            (P["eps_f"], P["t_f"]), (P["eps_h"], P["t_rs"]), (P["eps_r"], P["t_r"])]


def nfun_of(L):
    emax = max(e for e, _ in L)
    fs = np.linspace(8, 22, 141)
    ns = np.array([max(roots(tm_res, x, L, math.sqrt(emax)) or [1.0]) for x in fs])
    return lambda x: float(np.interp(x, fs, ns))


def resonances(tag):
    """Острые особенности: максимум потерь и максимум |e| (вход L и R) выше 13 ГГц."""
    f, S, T = lib.load(tag)
    out = {}
    V = np.array([lib.VA, lib.VB])
    for nm, v in (("A", lib.VA), ("B", lib.VB)):
        b = np.einsum("fij,j->fi", S, v)
        refl = (np.abs(b) ** 2).sum(axis=1)
        t = np.einsum("fmj,j->fm", T, v)
        rad = (np.abs(t) ** 2).sum(axis=1)
        loss = 1 - refl - rad
        sel = f >= 13.0
        i = np.where(sel)[0][np.argmax(loss[sel])]
        out[nm] = (f[i], loss[i], refl[i], rad[i])
    return f, out


if __name__ == "__main__":
    print("Сверка: резонанс (максимум потерь линейного канала выше 13 ГГц) против частоты ослепления TM0 голого стека")
    for tag in ("s4_t55_p090", "s4_t45_p090", "s4_t55_p000", "s4_t45_p000", "s3_t55_p090", "s3_t55_p030", "s3_t55_p000",
                "pq_r05", "pq_e135", "pq_r05e135", "pq_trs15", "pq_e17", "pk_a"):
        d = ROOT / tag
        if not (d / "data.npz").exists():
            print("  %-13s нет данных" % tag)
            continue
        P = json.load(open(d / "metrics.json", encoding="utf-8"))["params"]
        f, r = resonances(tag)
        L = stack(P)
        nf = nfun_of(L)
        fb = f_blind(12.3, P["theta"], P["phi"], nf)
        extra = ""
        if P.get("pkm") is not None:
            fb1 = f_blind(12.3, P["theta"], P["phi"], nfun_of(stack(P, 1.0)))
            dpk = P["D1"] + 2 * P["pkm"]
            ff = math.pi * dpk ** 2 / 4 / 131.021
            fbm = f_blind(12.3, P["theta"], P["phi"], nfun_of(stack(P, 1 + ff * (P["eps_d"] - 1))))
            extra = " | шайба D %.2f (заполнение %.2f): оценка при eps прокладки 1,0: %.2f; среднеобъёмной %.2f: %.2f" % (
                dpk, ff, fb1[0], 1 + ff * (P["eps_d"] - 1), fbm[0])
        print("  %-13s theta=%2.0f phi=%3.0f | eps_d %.2f t_d %.3f t_a %.2f t_rs %.1f t_r %.1f | TM0: n(14,5)=%.4f, ослепление %.2f ГГц | "
              "расчёт CST: канал A макс. потерь %.3f на %.3f ГГц (излуч. %.2f), канал B %.3f на %.3f ГГц (излуч. %.2f)%s" % (
                  tag, P["theta"], P["phi"], P["eps_d"], P["t_d"], P["t_a"], P["t_rs"], P["t_r"], nf(14.5), fb[0] if fb else float("nan"),
                  r["A"][1], r["A"][0], r["A"][3], r["B"][1], r["B"][0], r["B"][3], extra))

    print()
    print("Чувствительность запаса до ослепления (55°, плоскость вектора обратной решётки, шаг 12,3) к стеку best4:")
    P = json.load(open(r"C:\WORK\starlink_mini\cst\results\best4.json", encoding="utf-8"))["P"]
    base = stack(P)

    def rep(name, L, P_lat=12.3):
        nf = nfun_of(L)
        fb = f_blind(P_lat, 55, 90, nf)[0]
        d = P_lat * math.sqrt(3) / 2
        sv = C / (d * 14.5) - nf(14.5)
        ang = math.degrees(math.asin(sv)) if abs(sv) <= 1 else float("nan")
        print("  %-78s n(14,5) = %.4f | f_осл(55°) = %.2f ГГц, запас %+.2f ГГц (%+.1f %%) | угол ослепления на 14,5 ГГц: %.1f°" % (
            name, nf(14.5), fb, fb - 14.5, 100 * (fb - 14.5) / 14.5, ang))

    rep("best4 как в модели", base)
    for eh in (1.25, 1.45, 1.6):
        Q = dict(P); Q["eps_h"] = eh; Q["eps_d"] = eh
        rep("eps прокладки и сот %.2f" % eh, stack(Q))
    for eh in (1.25, 1.45, 1.6):
        Q = dict(P); Q["eps_h"] = eh
        rep("eps сот %.2f (прокладка 1,35)" % eh, stack(Q))
    for tr in (1.0, 1.5):
        Q = dict(P); Q["t_r"] = tr
        rep("обтекатель %.1f мм" % tr, stack(Q))
    for er in (3.5, 4.0):
        Q = dict(P); Q["eps_r"] = er
        rep("eps обтекателя %.1f" % er, stack(Q))
    # клеевые слои 4 x 0,075 мм (eps 3,0) вместо части сот: под и над каждой накладкой
    eg = 3.0
    Lg = [(P["eps_d"], P["t_d"] - 0.075), (eg, 0.075), (P["eps_f"], P["t_f"]), (eg, 0.075), (P["eps_h"], P["t_a"] - 0.15), (eg, 0.075),
          (P["eps_f"], P["t_f"]), (eg, 0.075), (P["eps_h"], P["t_rs"] - 0.15), (eg, 0.075), (P["eps_r"], P["t_r"])]
    rep("с клеевыми слоями 5 x 0,075 мм eps 3,0 (в пределах тех же толщин)", Lg)
    Lg2 = [(P["eps_d"], P["t_d"]), (eg, 0.075), (P["eps_f"], P["t_f"]), (eg, 0.075), (P["eps_h"], P["t_a"]), (eg, 0.075),
           (P["eps_f"], P["t_f"]), (eg, 0.075), (P["eps_h"], P["t_rs"]), (eg, 0.075), (P["eps_r"], P["t_r"])]
    rep("с клеевыми слоями 5 x 0,075 мм eps 3,0 (добавлены к толщинам)", Lg2)
    Q = dict(P); Q["t_a"] = 1.35
    rep("зазор накладок 1,35 мм (номинал патента)", stack(Q))
    Q = dict(P); Q["eps_d"] = 2.4
    rep("прокладка eps 2,4 (сплошной пластик по патенту), 1,157 мм", stack(Q))
    Q = dict(P); Q["eps_d"] = 2.4; Q["t_d"] = 0.8; Q["t_a"] = 1.35; Q["t_r"] = 1.5
    rep("номинал патента: прокладка 0,8 eps 2,4; зазор 1,35; обтекатель 1,5", stack(Q))
    print("  то же для шага 11,5 мм:")
    rep("best4 как в модели, шаг 11,5", base, 11.5)
    rep("с клеевыми слоями (добавлены), шаг 11,5", Lg2, 11.5)
    Q = dict(P); Q["eps_d"] = 2.4; Q["t_d"] = 0.8; Q["t_a"] = 1.35; Q["t_r"] = 1.5
    rep("номинал патента, шаг 11,5", stack(Q), 11.5)
