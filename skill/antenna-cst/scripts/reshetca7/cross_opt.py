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


# ================= кресты: широкий луч при сканировании до Θ (амплитуды и фазы)
# 1) симметричный подбор: одинаковые амплитуды и фазы у излучателей, переходящих друг в друга при отражениях x, y и x↔y;
# 2) подбор всех амплитуд и фаз, старт с лучшего симметричного, прежних решений и случайных возмущений;
# итог — проверка на 33/34/35 ГГц при θ0 = 0…Θ шагом 2° в E, H и диагонали; берётся самый широкий допустимый.
NIT = int(os.environ.get("NIT", "150"))
t0 = time.time()
fn = os.path.join("итог", "xopt_%s.json" % pp)
out = json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {"pp": pp, "N": A.N}
cls = {}
for i, (a_, b_) in enumerate(A.pos):
    cls.setdefault(tuple(sorted((round(abs(a_), 3), round(abs(b_), 3)))), []).append(i)
groups = list(cls.values())
gi = np.zeros(A.N, int)
for g, idx in enumerate(groups):
    gi[idx] = g
G = len(groups)


def sym(vv):                                     # vv = [фазы групп 1..G-1 (центр 0), амплитуды групп 0..G-1]
    ph = np.r_[0.0, vv[:G - 1]][gi]
    am = vv[G - 1:][gi]
    return am * np.exp(1j * ph)


def log(msg):
    print("%s Θ=%s %s (%.0f с)" % (pp, THS, msg, time.time() - t0), flush=True)


for Th in THS:
    key = "%g" % Th
    res = out.get(key, {})
    cands = []
    # --- 1. симметричный
    if "sym" not in res:
        bounds = [(-np.pi, np.pi)] * (G - 1) + [(0.1, 1.0)] * G
        bs = None
        for marg in ((3.0, -10.0), (2.5, -10.5), (2.0, -11.0)):
            dd = differential_evolution(lambda vv: J(sym(vv), Th, marg), bounds, popsize=20, maxiter=NIT, tol=0, seed=3,
                                        polish=False, updating="immediate", mutation=(0.5, 1.0), recombination=0.7)
            r = final(sym(dd.x), Th)
            r.update(amp=(abs(sym(dd.x)) / abs(sym(dd.x)).max()).round(3).tolist(), margin=marg, vv=dd.x.tolist())
            if r["ok"] and (bs is None or r["W"] > bs["W"]):
                bs = r
            bs = bs or r
        res["sym"] = bs
        log("симметричный: W %.1f %s" % (bs["W"], "ДОПУСТИМО" if bs["ok"] else "нет"))
        out[key] = res
        json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
    # --- 2. все амплитуды и фазы
    if "free" not in res:
        others = [i for i in range(A.N) if i != ctr]
        nv = len(others) + A.N

        def unpack(vv):
            ph = np.zeros(A.N)
            ph[others] = vv[:len(others)]
            return vv[len(others):] * np.exp(1j * ph)

        def pack(a):
            a = a / abs(a).max()
            return np.r_[np.angle(a[others] / a[ctr]), np.clip(abs(a), 0.1, 1.0)]
        seeds = []
        for src in (res.get("sym"),):
            if src:
                seeds.append(pack(np.array(src["amp"]) * np.exp(1j * np.radians(src["ph"]))))
        for f_ in ("wboth_%s.json", "wscan_%s.json"):
            p_ = os.path.join("итог", f_ % pp)
            if os.path.exists(p_):
                d_ = json.load(open(p_, encoding="utf-8"))
                for kk in [k for k in d_ if k.replace(".", "").isdigit() and float(k) >= Th]:
                    vals = [d_[kk]] if "W" in d_[kk] else list(d_[kk].values())
                    for v in vals:
                        if v and v.get("ok"):
                            seeds.append(pack(np.array(v.get("amp", [1.0] * A.N)) * np.exp(1j * np.radians(v["ph"]))))
        rng = np.random.default_rng(5)
        P = 6 * nv
        pop = list(seeds)
        while len(pop) < P:
            b = seeds[rng.integers(len(seeds))].copy() if seeds else np.r_[rng.uniform(-np.pi, np.pi, len(others)), np.ones(A.N)]
            b[:len(others)] = np.angle(np.exp(1j * (b[:len(others)] + rng.normal(0, 0.3, len(others)))))
            b[len(others):] = np.clip(b[len(others):] * rng.uniform(0.6, 1.2, A.N), 0.1, 1.0)
            pop.append(b)
        bounds = [(-np.pi, np.pi)] * len(others) + [(0.1, 1.0)] * A.N
        bf = None
        for marg in ((3.0, -10.0), (2.5, -10.5), (2.0, -11.0)):
            dd = differential_evolution(lambda vv: J(unpack(vv), Th, marg), bounds, popsize=6, maxiter=NIT, tol=0, seed=5,
                                        polish=False, init=np.array(pop[:P]), updating="immediate", mutation=(0.5, 1.0), recombination=0.7)
            r = final(unpack(dd.x), Th)
            r.update(amp=(abs(unpack(dd.x)) / abs(unpack(dd.x)).max()).round(3).tolist(), margin=marg)
            if r["ok"] and (bf is None or not bf["ok"] or r["W"] > bf["W"]):
                bf = r
            bf = bf or r
            pop[0] = dd.x
        res["free"] = bf
        log("все амплитуды и фазы: W %.1f %s" % (bf["W"], "ДОПУСТИМО" if bf["ok"] else "нет"))
    out[key] = res
    json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
