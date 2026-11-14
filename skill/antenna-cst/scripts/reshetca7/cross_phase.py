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


# ===== кресты, ТОЛЬКО ФАЗЫ (амплитуды равные): широкий луч, сохраняющий форму при сканировании до Θ
# А — симметричные фазы (одинаковые у излучателей, переходящих друг в друга при отражениях x, y и x↔y), 34 ГГц;
# Б — фазы всех излучателей, критерии сразу на 33/34/35 ГГц и углах 0, 5, …, Θ в E, H и диагонали;
# старт — симметричное решение и все прежние фазовые решения на сектор ≥ Θ; итог — проверка через 2° на 33/34/35 ГГц.
NIT = int(os.environ.get("NIT", "120"))
t0 = time.time()
Th = THS[0]
key = "%g" % Th
fn = os.path.join("итог", "xphase%s_%s.json" % (os.environ.get("SUF", ""), pp))
out = json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {"pp": pp, "N": A.N}
res = out.get(key, {})
ANGS = [float(t) for t in np.arange(0, Th + 0.1, 5)]
others = [i for i in range(A.N) if i != ctr]
cls = {}
for i, (a_, b_) in enumerate(A.pos):
    cls.setdefault(tuple(sorted((round(abs(a_), 3), round(abs(b_), 3)))), []).append(i)
groups = list(cls.values())
gi = np.zeros(A.N, int)
for g, idx in enumerate(groups):
    gi[idx] = g
G = len(groups)


def symp(vv):
    return np.exp(1j * np.r_[0.0, vv][gi])


def unpack(vv):
    ph = np.zeros(A.N)
    ph[others] = vv
    return np.exp(1j * ph)


def pack(a):
    return np.angle(a[others] / a[ctr])


SLO = float(os.environ.get("SLT_OPT", "-10.0"))     # критерий УБЛ при подборе
SLF = float(os.environ.get("SLT_FIN", "-10.0"))     # критерий УБЛ при итоговой проверке и отборе
SUF = os.environ.get("SUF", "")


def rec(aw, extra=None):
    angs = [float(t) for t in np.arange(0, Th + 0.1, 2)]
    W_, pen_ = check(aw, Th, freqs=("33", "34", "35"), angs=angs, margin=(3.0, SLF))
    r = {"W": W_, "ok": pen_ < 1e-6, "pen": pen_, "ph": np.degrees(np.angle(aw)).round(1).tolist(), "slt": SLF}
    if extra:
        r.update(extra)
    return r


if "sym" not in res:
    dd = differential_evolution(lambda vv: J(symp(vv), Th, (3.0, SLO)), [(-np.pi, np.pi)] * (G - 1), popsize=40, maxiter=NIT, tol=0, seed=3,
                                polish=False, updating="immediate", mutation=(0.5, 1.0), recombination=0.7)
    res["sym"] = rec(symp(dd.x))
    print("%s симметричные фазы: W %.1f %s (%.0f с)" % (pp, res["sym"]["W"], "ДОПУСТИМО" if res["sym"]["ok"] else "нет", time.time() - t0), flush=True)
    out[key] = res
    json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
seeds = [pack(np.exp(1j * np.radians(res["sym"]["ph"])))]
for _f in ("xphase_%s.json",):                      # прежнее фазовое решение — в старт
    _p = os.path.join("итог", _f % pp)
    if os.path.exists(_p):
        _v = json.load(open(_p, encoding="utf-8")).get(key, {}).get("phase")
        if _v:
            seeds.append(pack(np.exp(1j * np.radians(_v["ph"]))))
for f_ in ("wscan_%s.json",):
    d_ = json.load(open(os.path.join("итог", f_ % pp), encoding="utf-8"))
    for kk in [k for k in d_ if k.replace(".", "").isdigit() and float(k) >= Th]:
        for v in d_[kk].values():
            if v and v.get("ok"):
                seeds.append(pack(np.exp(1j * np.radians(v["ph"]))))
cands = [rec(unpack(s)) for s in seeds]
rng = np.random.default_rng(7)
P = 8 * len(others)
pop = list(seeds)
while len(pop) < P:
    b = seeds[rng.integers(len(seeds))] + rng.normal(0, 0.35, len(others))
    pop.append(np.angle(np.exp(1j * b)))


def Jf(vv):
    W, pen = check(unpack(vv), Th, freqs=("33", "34", "35"), angs=ANGS, margin=(3.0, SLO))
    return -W + pen


dd = differential_evolution(Jf, [(-np.pi, np.pi)] * len(others), popsize=8, maxiter=NIT, tol=0, seed=7, polish=False,
                            init=np.array(pop[:P]), updating="immediate", mutation=(0.5, 1.0), recombination=0.7)
cands.append(rec(unpack(dd.x)))
okc = [c for c in cands if c["ok"]]
best = max(okc, key=lambda c: c["W"]) if okc else max(cands, key=lambda c: c["W"])
res["phase"] = best
out[key] = res
json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
print("%s фазы всех излучателей: W %.1f %s (%.0f с)" % (pp, best["W"], "ДОПУСТИМО" if best["ok"] else "нет", time.time() - t0), flush=True)
