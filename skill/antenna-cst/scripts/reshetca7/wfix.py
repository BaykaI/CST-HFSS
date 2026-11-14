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


# ===== широкий луч ЗАДАННОЙ ширины во всём секторе ±Θ, только фазы: наименьший худший УБЛ
# python wfix.py <pp> <Θ> <W0>  -> итог/wfix_<pp>.json, ключ "<Θ>_<W0>"
# Требования в каждом направлении θ0 = 0…Θ (E, H, диагональ) на 33/34/35 ГГц: ширина по −3 дБ в плоскости сканирования ≥ W0
# (по нормали — во всех трёх сечениях), без провала в направлении луча, пульсации ≤ 3 дБ, КСВН ≤ 1,5; цель — худший УБЛ
# (вне связной области выше −10 дБ вокруг направления луча; если область захватывает лепесток, считается по уровню −6 дБ).
W0 = float(sys.argv[3])
NIT = int(os.environ.get("NIT", "120"))
Th = THS[0]
others = [i for i in range(A.N) if i != ctr]


def cut_strict(D, th0, ip):
    """строгий УБЛ в сечении (и в ортогональном ему) через направление луча: вне области выше −3 дБ и монотонного спуска"""
    pk = D[TH <= 90].max()
    res = -99.0
    for jp in (ip, (ip + 30) % 120):
        y = cut(D, jp) - pk
        c = 180 + int(round(th0)) if jp == ip else 180
        if y[c] < -3:
            continue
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
        out = np.r_[y[:j], y[k + 1:]]
        if out.size:
            res = max(res, float(out.max()))
    return res


def lines_strict(D, th0, ph0, nl=12, step=0.01):
    """строгий УБЛ вдоль nl прямых в (u, v) через направление луча (для треугольных и неупорядоченных сеток лепестки
    лежат не только в главных плоскостях): на каждой прямой — область выше −3 дБ и монотонный спуск, остальное — лепестки"""
    pk = D[TH <= 90].max()
    u0, v0 = np.sin(np.radians(th0)) * np.cos(np.radians(ph0)), np.sin(np.radians(th0)) * np.sin(np.radians(ph0))
    t = np.arange(-2.0, 2.0 + 1e-9, step)
    res = -99.0
    for k in range(nl):
        al = np.pi * k / nl
        u, v = u0 + t * np.cos(al), v0 + t * np.sin(al)
        r = np.hypot(u, v)
        ok = r < 0.995
        th = np.degrees(np.arcsin(np.minimum(r, 1)))
        ph = np.degrees(np.arctan2(v, u)) % 360
        it, ip = np.rint(th).astype(int), (np.rint(ph / 3).astype(int)) % len(PH)
        y = np.where(ok, D[np.minimum(it, 90), ip] - pk, -99.0)
        c = int(np.argmin(abs(t)))
        if y[c] < -3:
            return 0.0
        j = c
        while j > 0 and y[j - 1] >= -3:
            j -= 1
        kk = c
        while kk < len(y) - 1 and y[kk + 1] >= -3:
            kk += 1
        while j > 0 and y[j - 1] <= y[j] + 0.1:
            j -= 1
        while kk < len(y) - 1 and y[kk + 1] <= y[kk] + 0.1:
            kk += 1
        o = np.r_[y[:j], y[kk + 1:]]
        if o.size:
            res = max(res, float(o.max()))
    return res


def worst(aw, freqs=("34",), angs=None):
    angs = angs if angs is not None else [0.0, Th / 2, Th]
    sl, wmin, pen = -99.0, 1e9, 0.0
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
                    s, _ = sll_region(D)
                    rp = ripple(D, pk, w)
                else:
                    W, s, dip, rp, _ = wide_metrics(D, th0, ph0, ip)
                    if W == 0 and dip == 0:
                        dip = 3.0
                s = max(s, cut_strict(D, th0, ip), lines_strict(D, th0, PLANES[pl][0] if th0 else 0.0))   # строго, 12 прямых через луч
                if s == 0.0:                     # область −10 дБ не выделилась — считать УБЛ высоким
                    s = -3.0
                sl, wmin = max(sl, s), min(wmin, W)
                pen += 3.0 * dip + 15.0 * max(0.0, rp - 3.0)
            pen += 80.0 * max(0.0, A.vswr(a) - 1.5)
    return sl, wmin, pen


def J2(vv, freqs=("34",), angs=None):
    ph = np.zeros(A.N)
    ph[others] = vv
    sl, wmin, pen = worst(np.exp(1j * ph), freqs, angs)
    return sl + 4.0 * max(0.0, W0 - wmin) + pen


t0 = time.time()
fn = os.path.join("итог", "wfixl_%s_%g_%g.json" % (pp, THS[0], W0))
key = "%g_%g" % (Th, W0)
seeds = []
for f_ in ("wscan_%s.json", "xphase_%s.json", "xphases8_%s.json", "xphases9_%s.json"):
    p_ = os.path.join("итог", f_ % pp)
    if os.path.exists(p_):
        d_ = json.load(open(p_, encoding="utf-8"))
        for k, v in d_.items():
            if isinstance(v, dict):
                for vv in v.values():
                    if isinstance(vv, dict) and "ph" in vv:
                        p = np.radians(vv["ph"])
                        seeds.append(np.angle(np.exp(1j * (p[others] - p[ctr]))))
seeds.append(np.zeros(len(others)))                    # равномерное распределение (узкий луч)
for b in np.radians(np.arange(60, 721, 60)):            # квадратичная расфокусировка разной силы
    p = b * (np.hypot(x, y) / R) ** 2
    seeds.append(np.angle(np.exp(1j * (p[others] - p[ctr]))))
rng = np.random.default_rng(9)
P = 8 * len(others)
pop = list(seeds[:P])
while len(pop) < P:
    pop.append(np.angle(np.exp(1j * (seeds[rng.integers(len(seeds))] + rng.normal(0, 0.4, len(others))))))
ANG5 = [float(t) for t in np.arange(0, Th + 0.1, 5)]
dd = differential_evolution(lambda vv: J2(vv, ("33", "34", "35"), ANG5), [(-np.pi, np.pi)] * len(others), popsize=8,
                            maxiter=NIT, tol=0, seed=9, polish=False, init=np.array(pop), updating="immediate",
                            mutation=(0.5, 1.0), recombination=0.7)
ph = np.zeros(A.N)
ph[others] = dd.x
aw = np.exp(1j * ph)
sl, wmin, pen = worst(aw, ("33", "34", "35"), [float(t) for t in np.arange(0, Th + 0.1, 2)])
out = json.load(open(fn, encoding="utf-8")) if os.path.exists(fn) else {"pp": pp}
from strict_lib import sll_strict
_ss = -99.0
for th0 in np.arange(0, Th + 0.1, 2):
    for pl_, (ph0_, ip_) in ([("E", PLANES["E"])] if th0 == 0 else list(PLANES.items())):
        for f_ in ("33", "34", "35"):
            _ss = max(_ss, sll_strict(pattern(A, steer(A.pos, aw, float(th0), ph0_), f_), float(th0), ph0_))
out[key] = {"sll_strict": _ss, "W0": W0, "Theta": Th, "sll": sl, "Wmin": wmin, "pen": pen, "ok": pen < 1e-6 and wmin >= W0 - 0.5,
            "ph": np.degrees(ph).round(1).tolist()}
json.dump(out, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
print("%s Θ=%g W0=%g: строгий УБЛ (полусфера) %.1f дБ; худший УБЛ %.1f дБ, наименьшая ширина %.1f°, %s (%.0f с)" % (
    pp, Th, W0, _ss, sl, wmin, "ДОПУСТИМО" if out[key]["ok"] else "нет", time.time() - t0), flush=True)
