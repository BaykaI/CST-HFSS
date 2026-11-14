# -*- coding: utf-8 -*-
"""Широкий луч «вкл/выкл + фаза»: включено подмножество элементов (остальные выключены), фазы включённых подбираются
(поправки к линейному набегу) под ширину ≥ W0 и строгий УБЛ на ±Θ=20°. Без аттенюаторов: амплитуды 0 или 1.
  python sub_onoff.py <pp> <набор> <W0>  -> итог/onoff_<pp>_<набор>_<W0>.json
наборы: c1 c3 c4 c7 c9x c9y c13 c19"""
import json
import sys
import time
import numpy as np
from scipy.optimize import differential_evolution
from synth import Array, steer, FR
from wide_lib import pattern
from strict_lib import sll_strict
from scan_study import wide_metrics, PLANES

pp, NAME, W0 = sys.argv[1], sys.argv[2], float(sys.argv[3])
src = open("wfix.py", encoding="utf-8").read()
exec(src[src.index("def lines_strict"):src.index("def worst(")])
from synth import TH, PH  # noqa: E402
A = Array(pp)
x, y = A.pos.T
r = np.hypot(x, y)
SETS = {"c1": r < 1, "c7": r < 7.5, "c13": r < 13, "c19": r < 15,
        "c3": np.hypot(x - 3.6, y - 2.1) < 4.5,                     # треугольник из трёх соседей
        "c4": np.hypot(x - 3.6, y) < 6.6,                           # ромб: 2 по x + 2 по y
        "c9x": (r < 7.5) | ((abs(y) < 1) & (r < 15)),               # семёрка + 2 вдоль рядов
        "c9y": (r < 7.5) | ((abs(x) < 1) & (r < 13))}               # семёрка + 2 поперёк рядов
on = np.where(SETS[NAME])[0]
ref = on[np.argmin(r[on])]
oth = [i for i in on if i != ref]


def amp(vv):
    a = np.zeros(A.N, complex)
    a[ref] = 1
    a[oth] = np.exp(1j * vv)
    return a


def evalw(a, freqs, angs, strict=False):
    sl, wmin = -99.0, 99.0
    for t in angs:
        for pl, (ph0, ip) in ([("E", PLANES["E"])] if t == 0 else PLANES.items()):
            aa = steer(A.pos, a, float(t), ph0)
            for f in freqs:
                D = pattern(A, aa, f)
                w, *_ = wide_metrics(D, float(t), ph0, ip)
                s = sll_strict(D, float(t), ph0) if strict else lines_strict(D, float(t), ph0 if t else 0.0)
                sl, wmin = max(sl, s), min(wmin, w if w > 0 else 0)
    return sl, wmin


def J(vv):
    sl, wmin = evalw(amp(vv), ("33", "35"), (0, 10, 20))
    return sl + 3.0 * max(0.0, W0 - wmin)


t0 = time.time()
n = len(oth)
s0, w0 = evalw(amp(np.zeros(n)), FR, range(0, 21, 5), True)
if n:
    it = 60 if n <= 8 else 40
    dd = differential_evolution(J, [(-np.pi, np.pi)] * n, popsize=max(8, 90 // n), maxiter=it, tol=0, seed=2, polish=False,
                                x0=np.zeros(n), updating="immediate")
    a = amp(dd.x)
else:
    a = amp(np.zeros(0))
s1, w1 = evalw(a, FR, range(0, 21, 5), True)
# покомпонентно: строгий УБЛ на каждом угле и в каждой плоскости
per = {}
for t in range(0, 21, 5):
    for pl, (ph0, ip) in ([("E", PLANES["E"])] if t == 0 else PLANES.items()):
        per["%s%d" % (pl, t)] = round(evalw_one := max(sll_strict(pattern(A, steer(A.pos, a, float(t), ph0), f), float(t), ph0) for f in FR), 1)
print("%s %s (%d вкл) W0=%g: равные фазы — УБЛ %.1f дБ, ширина %.0f°; подбор — УБЛ %.1f дБ, ширина %.0f° (±20°, строго) %s [%.0f с]"
      % (pp, NAME, len(on), W0, s0, w0, s1, w1, per, time.time() - t0), flush=True)
json.dump({"pp": pp, "set": NAME, "on": on.tolist(), "W0": W0, "ph": np.degrees(np.angle(a[on])).round(1).tolist(),
           "sll": s1, "W": w1, "sll0": s0, "W00": w0, "per": per},
          open(r"итог\onoff_%s_%s_%g.json" % (pp, NAME, W0), "w", encoding="utf-8"), ensure_ascii=False)
