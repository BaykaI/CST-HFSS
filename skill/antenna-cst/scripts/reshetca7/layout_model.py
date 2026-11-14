# -*- coding: utf-8 -*-
"""Быстрое сравнение компоновок (без CST): ДН каждого элемента = ДН центрального конусного излучателя в решётке 6×6, 7,2 мм
(из покомпонентного расчёта), сдвинутая в позицию элемента; взаимная связь не учитывается (КСВН не считается).
  python layout_model.py <расстановка> [W0 ...]  -> итог/lm_<расстановка>.json
Расстановки: sq36 (6×6, 7,2), cross20, hex19, hex37 (треугольная сетка 7,2 мм), sun20, sun36 (спираль Ферма, мин. 7,2 мм),
             hex19r, hex37r — треугольные со случайным «дрожанием»? (нет — только регулярные).
Узкий луч: сектор при строгом УБЛ ≤ −10 дБ (E, H, диагональ; 33/34/35 ГГц). Широкий: луч ширины ≥ W0 во всём секторе ±20°,
одни фазы, наименьший строгий УБЛ (подбор фаз всех элементов)."""
import json
import os
import sys
import time

import numpy as np
from scipy.optimize import differential_evolution

from synth import Array, steer, TH, PH, THr, PHr
from wide_lib import pattern, cut, width_cut, CUTS
from scan_study import wide_metrics, PLANES
from strict_lib import sll_strict

d = 7.2
FR = ("33", "34", "35")


def layout(name):
    if name == "sq36":
        g = (np.arange(6) - 2.5) * d
        return np.array([(x, y) for x in g for y in g])
    if name == "cross20":
        g = (np.arange(6) - 2.5) * d
        return np.array([(x, y) for x in g for y in g if min(abs(x), abs(y)) < d])
    if name.startswith("hex"):
        n = int(name[3:])
        R = {7: 1, 19: 2, 37: 3}[n]
        pts = []
        for i in range(-R, R + 1):
            for j in range(-R, R + 1):
                if abs(i + j) <= R:
                    pts.append((d * (i + j / 2), 6.3 * j))           # шаг рядов 6,3 мм (а не 6,235): узлы ложатся на сетку CST
        return np.array(pts)
    if name.startswith("sun"):
        n = int(name[3:])
        ga = np.pi * (3 - np.sqrt(5))
        for c in np.arange(4.0, 12.0, 0.02):                  # наименьший масштаб, при котором мин. расстояние ≥ d
            k = np.arange(n) + 0.5
            p = np.c_[c * np.sqrt(k) * np.cos(k * ga), c * np.sqrt(k) * np.sin(k * ga)]
            dd = np.hypot(p[:, None, 0] - p[None, :, 0], p[:, None, 1] - p[None, :, 1]) + np.eye(n) * 99
            if dd.min() >= d:
                return p - p.mean(0)
    raise ValueError(name)


class Model:
    def __init__(self, pos, ref="pp_g36_d7p2_K"):
        R = Array(ref)
        c = int(np.argmin(np.hypot(*R.pos.T)))
        self.pos, self.N = pos, len(pos)
        u, v = np.sin(THr) * np.cos(PHr), np.sin(THr) * np.sin(PHr)
        self.E = {}
        for f in FR:
            k = 2 * np.pi * float(f) / 299.792458
            Et, Ep = R.E[f][0][c], R.E[f][1][c]
            ph = np.exp(1j * k * ((pos[:, 0] - R.pos[c, 0])[:, None, None] * u + (pos[:, 1] - R.pos[c, 1])[:, None, None] * v))
            self.E[f] = (Et[None] * ph, Ep[None] * ph)

    def field(self, a, f):
        Et, Ep = self.E[f]
        return np.tensordot(a, Et, 1), np.tensordot(a, Ep, 1)

    def vswr(self, a):
        return 1.0


def narrow(A):
    res = {}
    for pl, (ph0, ip) in PLANES.items():
        sec, rows = None, []
        for t in range(0, 41, 2):
            a = steer(A.pos, np.ones(A.N), float(t), ph0)
            s = max(sll_strict(pattern(A, a, f), float(t), ph0) for f in FR)
            rows.append(s)
            if s > -10 and sec is None:
                sec = t - 2
        res[pl] = {"sector": 40 if sec is None else max(sec, -2), "sll": rows}
    a0 = np.ones(A.N)
    Dp = pattern(A, a0, "34")
    res["D0"] = float(Dp[0, 0])
    res["W"] = min(width_cut(cut(Dp, ip), Dp[TH <= 90].max() - 3)[0] for ip in CUTS.values())
    return res


def cut_strict(D, th0, ip):
    pk = D[TH <= 90].max()
    y = cut(D, ip) - pk
    c = 180 + int(round(th0))
    if y[c] < -3:
        return 0.0
    j = c
    while j > 0 and y[j - 1] >= -3:
        j -= 1
    k = c
    while k < len(y) - 1 and y[k + 1] >= -3:
        k += 1
    while j > 0 and y[j - 1] <= y[j] + 0.1:
        j -= 1
    while k < len(y) - 1 and y[k + 1] <= y[k] + 0.1:
        k += 1
    o = np.r_[y[:j], y[k + 1:]]
    return float(o.max()) if o.size else -99.0


def wide(A, W0, Th=20.0, nit=100):
    others = list(range(1, A.N))
    ANG = [0.0, 5.0, 10.0, 15.0, 20.0]

    def worst(aw, freqs, angs):
        sl, wmin, pen = -99.0, 1e9, 0.0
        for th0 in angs:
            for pl, (ph0, ip) in ([("E", PLANES["E"])] if th0 == 0 else list(PLANES.items())):
                a = steer(A.pos, aw, th0, ph0)
                for f in freqs:
                    D = pattern(A, a, f)
                    if th0 == 0:
                        pk = D[TH <= 90].max()
                        W, dip = 1e9, 0.0
                        for i_ in CUTS.values():
                            w_, dd = width_cut(cut(D, i_), pk - 3)
                            W, dip = min(W, w_), max(dip, dd)
                        s = max(cut_strict(D, 0.0, i_) for i_ in CUTS.values())
                    else:
                        W, _, dip, rp, _ = wide_metrics(D, th0, ph0, ip)
                        s = cut_strict(D, th0, ip)
                    sl, wmin, pen = max(sl, s), min(wmin, W), pen + 3.0 * dip
        return sl, wmin, pen

    def J(vv):
        ph = np.r_[0.0, vv]
        sl, wmin, pen = worst(np.exp(1j * ph), ("33", "35"), ANG)
        return sl + 4.0 * max(0.0, W0 - wmin) + pen

    rng = np.random.default_rng(4)
    r = np.hypot(*A.pos.T) / np.hypot(*A.pos.T).max()
    seeds = [np.angle(np.exp(1j * (b * r ** 2)))[1:] for b in np.radians(np.arange(30, 721, 30))]
    P = 8 * len(others)
    pop = seeds + [np.angle(np.exp(1j * (seeds[rng.integers(len(seeds))] + rng.normal(0, 0.5, len(others)))))
                   for _ in range(P - len(seeds))]
    dd = differential_evolution(J, [(-np.pi, np.pi)] * len(others), popsize=8, maxiter=int(os.environ.get("NIT", nit)), tol=0, seed=4, polish=False,
                                init=np.array(pop[:P]), updating="immediate", mutation=(0.5, 1.0), recombination=0.7)
    aw = np.exp(1j * np.r_[0.0, dd.x])
    sl, wmin, pen = worst(aw, FR, [float(t) for t in range(0, 21, 2)])
    ss = -99.0                                                     # строгий по полусфере
    for th0 in range(0, 21, 4):
        for pl, (ph0, ip) in ([("E", PLANES["E"])] if th0 == 0 else list(PLANES.items())):
            for f in FR:
                ss = max(ss, sll_strict(pattern(A, steer(A.pos, aw, float(th0), ph0), f), float(th0), ph0))
    return {"W0": W0, "Wmin": wmin, "sll_cut": sl, "sll_strict": ss, "pen": pen, "ph": np.degrees(np.r_[0.0, dd.x]).round(1).tolist()}


if __name__ == "__main__":
    name = sys.argv[1]
    W0s = [float(w) for w in sys.argv[2:]] or [16.0, 20.0, 25.0]
    t0 = time.time()
    pos = layout(name)
    A = Model(pos)
    out = {"layout": name, "N": A.N, "pos": pos.round(3).tolist(), "narrow": narrow(A), "wide": {}}
    n = out["narrow"]
    print("%s N=%d: узкий КНД %.1f дБи, W %.1f°, сектор E/H/D %d/%d/%d (%.0f с)" % (
        name, A.N, n["D0"], n["W"], n["E"]["sector"], n["H"]["sector"], n["D"]["sector"], time.time() - t0), flush=True)
    for W0 in W0s:
        r = wide(A, W0)
        out["wide"]["%g" % W0] = r
        print("%s широкий W≥%g на ±20°: Wmin %.1f°, строгий УБЛ %.1f дБ (%.0f с)" % (name, W0, r["Wmin"], r["sll_strict"], time.time() - t0),
              flush=True)
        json.dump(out, open(os.path.join("итог", "lm_%s_%s.json" % (name, "-".join(sys.argv[2:]) or "all")), "w", encoding="utf-8"), ensure_ascii=False)
