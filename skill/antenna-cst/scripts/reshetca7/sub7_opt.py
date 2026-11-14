# -*- coding: utf-8 -*-
"""Подбор 6 фаз центральной семёрки (поправки к линейному набегу), чтобы луч ширины ≥ W0 держал строгий УБЛ на ±Θ.
  python sub7_opt.py <pp> <W0>  -> итог/sub7opt_<pp>_<W0>.json"""
import json
import sys
import numpy as np
from scipy.optimize import differential_evolution
from synth import Array, steer, FR
from wide_lib import pattern
from strict_lib import sll_strict
from scan_study import wide_metrics, PLANES

pp, W0 = sys.argv[1], float(sys.argv[2])
src = open("wfix.py", encoding="utf-8").read()
exec(src[src.index("def lines_strict"):src.index("def worst(")])
from synth import TH, PH  # noqa: E402
A = Array(pp)
idx = np.where(np.hypot(*A.pos.T) < 7.5)[0]
c = idx[np.argmin(np.hypot(*A.pos[idx].T))]
oth = [i for i in idx if i != c]


def amp(vv):
    a = np.zeros(A.N, complex)
    a[c] = 1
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


dd = differential_evolution(J, [(-np.pi, np.pi)] * 6, popsize=15, maxiter=60, tol=0, seed=2, polish=False,
                            x0=np.zeros(6), updating="immediate")
a = amp(dd.x)
s0, w0 = evalw(amp(np.zeros(6)), FR, range(0, 21, 5), True)
s1, w1 = evalw(a, FR, range(0, 21, 5), True)
print("%s W0=%g: равные фазы — УБЛ %.1f дБ, ширина %.0f°; подбор — УБЛ %.1f дБ, ширина %.0f° (на ±20°, строго)" % (pp, W0, s0, w0, s1, w1), flush=True)
json.dump({"pp": pp, "W0": W0, "ph": np.degrees(np.angle(a)).round(1).tolist(), "sll": s1, "W": w1, "sll0": s0, "W00": w0},
          open(r"итог\sub7opt_%s_%g.json" % (pp, W0), "w", encoding="utf-8"), ensure_ascii=False)
