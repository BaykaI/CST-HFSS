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


# ---- амплитуды и фазы: подбор всех амплитуд (0,15…1) и фаз, старт с лучших фазовых решений и законов спада
def final2(aw, Th):
    r = final(aw, Th)
    r["amp"] = (abs(aw) / abs(aw).max()).round(3).tolist()
    return r


t0 = time.time()
src = json.load(open(os.path.join("итог", "wscan_%s.json" % pp), encoding="utf-8"))
fn = os.path.join("итог", "wboth_%s.json" % pp)
out = json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {"pp": pp, "N": A.N}
others = [i for i in range(A.N) if i != ctr]
NIT = int(os.environ.get("NIT", "80"))


def unpack(vv):
    ph = np.zeros(A.N)
    ph[others] = vv[:len(others)]
    return vv[len(others):] * np.exp(1j * ph)


for Th in THS:
    key = "%g" % Th
    if key in out:
        continue
    seeds = []
    for k, v in src.get(key, {}).items():
        if v and v["ok"]:
            p = np.radians(v["ph"])
            seeds.append(np.r_[np.angle(np.exp(1j * (p[others] - p[ctr]))), np.ones(A.N)])
    if Th == 0:                                       # по нормали — ещё и решения подбора только для нормали
        import glob as _g
        for f_ in _g.glob(os.path.join("итог", "wphase_%s_*.json" % pp)):
            d_ = json.load(open(f_, encoding="utf-8"))
            for v in (d_["fam"].values() if "fam" in d_ else [d_["best"]]):
                if v["ok"]:
                    p = np.radians(v["ph"])
                    seeds.append(np.r_[np.angle(np.exp(1j * (p[others] - p[ctr]))), np.ones(A.N)])
    if not seeds:
        seeds = [np.r_[np.zeros(len(others)), np.ones(A.N)]]
    rng = np.random.default_rng(1)
    nv = len(others) + A.N
    P = 6 * nv
    pop = list(seeds)
    while len(pop) < P:
        b = seeds[rng.integers(len(seeds))].copy()
        b[:len(others)] = np.angle(np.exp(1j * (b[:len(others)] + rng.normal(0, 0.4, len(others)))))
        b[len(others):] = np.clip(b[len(others):] * rng.uniform(0.5, 1.0, A.N), 0.15, 1.0)
        pop.append(b)
    bounds = [(-np.pi, np.pi)] * len(others) + [(0.15, 1.0)] * A.N
    cands = []
    for sd in seeds:                                  # фазовые решения сами по себе — запасной вариант
        r = final2(unpack(sd), Th)
        r["margin"] = "фазовое"
        cands.append(r)
    for marg in ((3.0, -10.0), (2.5, -10.5), (2.0, -11.0)):
        nit = NIT * (2 if Th == 0 else 1)
        dd = differential_evolution(lambda vv: J(unpack(vv), Th, marg), bounds, popsize=6, maxiter=nit, tol=0, seed=1,
                                    polish=False, init=np.array(pop[:P]), updating="immediate", mutation=(0.5, 1.0), recombination=0.7)
        r = final2(unpack(dd.x), Th)
        r["margin"] = marg
        cands.append(r)
        pop[0] = dd.x                                 # следующий запас стартует с найденного
    okc = [c for c in cands if c["ok"]]
    best = max(okc, key=lambda c: c["W"]) if okc else max(cands, key=lambda c: c["W"])
    out[key] = best
    print("%s Θ=%g° амплитуды и фазы W %5.1f %s (%.0f с)" % (pp, Th, best["W"], "ДОПУСТИМО" if best["ok"] else "нет", time.time() - t0), flush=True)
    json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
