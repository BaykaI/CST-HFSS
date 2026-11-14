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


# ===== второй проход для креста: подбор всех амплитуд и фаз сразу по 33/34/35 ГГц и углам 0, 5, 10, 15, 20° (E, H, диагональ)
NIT = int(os.environ.get("NIT", "100"))
t0 = time.time()
Th = THS[0]
key = "%g" % Th
fn = os.path.join("итог", "xopt_%s.json" % pp)
out = json.load(open(fn, encoding="utf-8"))
res = out[key]
ANGS = [float(t) for t in np.arange(0, Th + 0.1, 5)]
others = [i for i in range(A.N) if i != ctr]


def unpack(vv):
    ph = np.zeros(A.N)
    ph[others] = vv[:len(others)]
    return vv[len(others):] * np.exp(1j * ph)


def pack(a):
    a = a / abs(a).max()
    return np.r_[np.angle(a[others] / a[ctr]), np.clip(abs(a), 0.1, 1.0)]


def Jf(vv, marg):
    W, pen = check(unpack(vv), Th, freqs=("33", "34", "35"), angs=ANGS, margin=marg)
    return -W + pen


seeds = [pack(np.array(v["amp"]) * np.exp(1j * np.radians(v["ph"]))) for k, v in res.items() if (k in ("sym", "free") or k.startswith("refine")) and v]
rng = np.random.default_rng(int(os.environ.get("SEED", "11")))
nv = len(others) + A.N
P = 5 * nv
pop = list(seeds)
while len(pop) < P:
    b = seeds[rng.integers(len(seeds))].copy()
    b[:len(others)] = np.angle(np.exp(1j * (b[:len(others)] + rng.normal(0, 0.2, len(others)))))
    b[len(others):] = np.clip(b[len(others):] * rng.uniform(0.7, 1.15, A.N), 0.1, 1.0)
    pop.append(b)
bounds = [(-np.pi, np.pi)] * len(others) + [(0.1, 1.0)] * A.N
best = None
for marg in ((3.0, -10.0), (2.5, -10.3)):
    dd = differential_evolution(lambda vv: Jf(vv, marg), bounds, popsize=5, maxiter=NIT, tol=0, seed=int(os.environ.get("SEED", "11")), polish=False,
                                init=np.array(pop[:P]), updating="immediate", mutation=(0.5, 1.0), recombination=0.7)
    r = final(unpack(dd.x), Th)
    r.update(amp=(abs(unpack(dd.x)) / abs(unpack(dd.x)).max()).round(3).tolist(), margin=marg)
    if r["ok"] and (best is None or not best["ok"] or r["W"] > best["W"]):
        best = r
    best = best or r
    pop[0] = dd.x
    print("%s запас %s: W %.1f %s (%.0f с)" % (pp, marg, r["W"], "ДОПУСТИМО" if r["ok"] else "нет", time.time() - t0), flush=True)
res[os.environ.get("KEY", "refine")] = best
out[key] = res
json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
print("%s второй проход: W %.1f %s" % (pp, best["W"], "ДОПУСТИМО" if best["ok"] else "нет"), flush=True)
