# -*- coding: utf-8 -*-
"""Расширение луча одними фазами с сохранением качества при сканировании (амплитуды равные).
  python wide_scan_opt.py <pp> <Θ через запятую, напр. 0,10,20,30> [free]
Для каждого сектора Θ ищется фазовое распределение φw, у которого луч, отклонённый добавкой линейной фазы на любой угол
θ0 ≤ Θ в E-, H- и диагональной плоскости, остаётся допустимым: в направлении θ0 нет провала глубже 3 дБ, пульсации
внутри луча ≤ 3 дБ, УБЛ вне связной области выше −10 дБ ≤ −10 дБ, активный КСВН ≤ 1,5. Цель — наибольшая наименьшая ширина
луча по −3 дБ (по нормали — по E/H/D-сечениям, при отклонении — в плоскости сканирования).
Способы: квадратичная расфокусировка β r²; полином β2 r² + β4 r⁴; раздельная x²/y²; (free) подбор фаз всех излучателей,
начиная с лучшего из законов. При подборе — 34 ГГц и углы {0, Θ/2, Θ}; итог проверяется на 33/34/35 ГГц и углах 0…Θ шагом 2°.
-> итог/wscan_<pp>.json"""
import itertools
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

from synth import Array, steer, TH, PH
from wide_lib import pattern, cut, width_cut, sll_region, ripple, CUTS
from scan_study import wide_metrics, PLANES

pp = sys.argv[1]
THS = [float(t) for t in sys.argv[2].split(",")]
FREE = len(sys.argv) > 3 and sys.argv[3] == "free"
A = Array(pp)
x, y = A.pos[:, 0], A.pos[:, 1]
R = np.hypot(x, y).max()
rn, u, v = np.hypot(x, y) / R, x / R, y / R
ctr = int(np.argmin(np.hypot(x, y)))
FAM = {"квадратичная": (lambda p: p[0] * rn ** 2, 1), "полином r²+r⁴": (lambda p: p[0] * rn ** 2 + p[1] * rn ** 4, 2),
       "раздельная x²/y²": (lambda p: p[0] * u ** 2 + p[1] * v ** 2, 2)}


def check(aw, Th, freqs=("34",), angs=None, margin=(3.0, -10.0)):
    """-> (W, штраф): W — наименьшая ширина; штраф > 0, если критерии нарушены"""
    RIPT, SLT = margin
    angs = angs if angs is not None else sorted({0.0, Th / 2, Th})
    Wmin, pen = 1e9, 0.0
    for th0 in angs:
        planes = [("E", PLANES["E"])] if th0 == 0 else list(PLANES.items())
        for pl, (ph0, ip) in planes:
            a = steer(A.pos, aw, th0, ph0)
            for f in freqs:
                D = pattern(A, a, f)
                if th0 == 0:
                    pk = D[TH <= 90].max()
                    w, dip = {}, 0.0
                    for nm, i_ in CUTS.items():
                        w[nm], dd = width_cut(cut(D, i_), pk - 3)
                        dip = max(dip, dd)
                    W = min(w.values())
                    sll, _ = sll_region(D)
                    rp = ripple(D, pk, w)
                else:
                    W, sll, dip, rp, _ = wide_metrics(D, th0, ph0, ip)
                    if W == 0 and dip == 0:
                        dip = 3.0
                Wmin = min(Wmin, W)
                pen += 3.0 * dip + 12.0 * max(0.0, sll - SLT) + 15.0 * max(0.0, rp - RIPT)
            pen += 80.0 * max(0.0, A.vswr(a) - 1.5) if f == freqs[-1] else 0.0
    return Wmin, pen


def J(aw, Th, margin=(3.0, -10.0)):
    W, pen = check(aw, Th, margin=margin)
    return -W + pen


def final(aw, Th):
    angs = [float(t) for t in np.arange(0, Th + 0.1, 2)]
    W, pen = check(aw, Th, freqs=("33", "34", "35"), angs=angs)
    return {"W": W, "ok": pen < 1e-6, "pen": pen, "ph": np.degrees(np.angle(aw)).round(1).tolist()}


t0 = time.time()
fn = os.path.join("итог", "wscan_%s.json" % pp)
out = json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {"pp": pp, "N": A.N}
G1 = np.radians(np.arange(0, 721, 10))
G2 = np.radians(np.arange(-360, 721, 30))
for Th in THS:
    key = "%g" % Th
    res = out.get(key, {})
    for nm, (f, npar) in FAM.items():
        if nm in res:
            continue
        grid = ((g,) for g in G1) if npar == 1 else itertools.product(G2, G2)
        best = None
        for p in grid:
            aw = np.exp(1j * f(p))
            j = J(aw, Th)
            if best is None or j < best[0]:
                best = (j, aw, p)
        r = final(best[1], Th)
        r["p"] = np.degrees(best[2]).tolist()
        if not r["ok"]:                      # запас: сузить до допустимого по всем частотам и углам
            for marg in ((2.5, -10.5), (2.0, -11.0), (1.5, -11.5)):
                grid = ((g,) for g in G1) if npar == 1 else itertools.product(G2, G2)
                cand = min(((J(np.exp(1j * f(p)), Th, marg), p) for p in grid), key=lambda t: t[0])
                r2 = final(np.exp(1j * f(cand[1])), Th)
                if r2["ok"]:
                    r = r2
                    r["p"] = np.degrees(cand[1]).tolist()
                    r["margin"] = marg
                    break
        res[nm] = r
        print("%s Θ=%g° %-18s W %5.1f %s  (%.0f с)" % (pp, Th, nm, r["W"], "ДОПУСТИМО" if r["ok"] else "нет", time.time() - t0), flush=True)
    if FREE and "подбор фаз" not in res:
        others = [i for i in range(A.N) if i != ctr]
        seeds = [np.radians(res[nm]["ph"]) for nm in FAM if res[nm]["ok"]] or [np.zeros(A.N)]
        rng = np.random.default_rng(1)
        P = 8 * len(others)
        pop = [np.angle(np.exp(1j * (s[others] - s[ctr]))) for s in seeds]
        while len(pop) < P:
            b = pop[rng.integers(len(seeds))] + rng.normal(0, 0.4, len(others))
            pop.append(np.angle(np.exp(1j * b)))

        def unpack(vv):
            ph = np.zeros(A.N)
            ph[others] = vv
            return np.exp(1j * ph)
        best = None
        for marg in ((2.5, -10.5), (2.0, -11.0)):
            dd = differential_evolution(lambda vv: J(unpack(vv), Th, marg), [(-np.pi, np.pi)] * len(others), popsize=8, maxiter=60,
                                        tol=0, seed=1, polish=False, init=np.array(pop[:P]), updating="immediate",
                                        mutation=(0.5, 1.0), recombination=0.7)
            r = final(unpack(dd.x), Th)
            r["margin"] = marg
            if r["ok"]:
                best = r
                break
            best = best or r
        res["подбор фаз"] = best
        print("%s Θ=%g° подбор фаз        W %5.1f %s  (%.0f с)" % (pp, Th, best["W"], "ДОПУСТИМО" if best["ok"] else "нет",
                                                              time.time() - t0), flush=True)
    out[key] = res
    json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
