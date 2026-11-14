# -*- coding: utf-8 -*-
"""Своя таблица фаз на каждое направление широкого луча: набор включённых элементов фиксирован, фазы подбираются
отдельно для угла θ0 и плоскости (поправки к линейному набегу), критерий — строгий УБЛ (полусфера) на 33/34/35 ГГц
при ширине ≥ W0. Амплитуды 0/1.
  python sub_perangle.py <pp> <набор> <W0> <θ0,...>  -> итог/perang_<pp>_<набор>_<W0>.json"""
import json
import os
import sys
import time
import numpy as np
from scipy.optimize import differential_evolution
from synth import Array, steer, FR
from wide_lib import pattern, cut, X
from strict_lib import sll_strict
from scan_study import wide_metrics, PLANES
from synth import TH, PH
RC = float(__import__("os").environ.get("RC", "35"))   # вне конуса RC° от оси луча — всё ниже порога
_CM = {}
def cone_sll(D, t0, p0):
    k = (t0, p0)
    if k not in _CM:
        th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
        c = np.sin(th)*np.sin(np.radians(t0))*np.cos(ph-np.radians(p0)) + np.cos(th)*np.cos(np.radians(t0))
        _CM[k] = (TH[:, None] <= 90) & (np.degrees(np.arccos(np.clip(c, -1, 1))) > RC)
    return float(D[_CM[k]].max() - D[TH <= 90].max())
PT = 0.5                                                                        # допустимый спад на θ0 от максимума, дБ

pp, NAME, W0 = sys.argv[1], sys.argv[2], float(sys.argv[3])
ANG = [float(t) for t in sys.argv[4].split(",")]
A = Array(pp)
x, y = A.pos.T
r = np.hypot(x, y)
SETS = {"c7": r < 7.5, "c13": r < 13, "c19": r < 15, "c37": r < 99,
        "c9x": (r < 7.5) | ((abs(y) < 1) & (r < 15)), "c9y": (r < 7.5) | ((abs(x) < 1) & (r < 13))}
if NAME in SETS:
    on = np.where(SETS[NAME])[0]
else:                                                                           # «c7+12+20»: семёрка + элементы по номерам (0-based)
    base, *extra = NAME.split("+")
    on = np.array(sorted(set(np.where(SETS[base])[0]) | {int(e) for e in extra}))
ref = on[np.argmin(r[on])]
oth = [i for i in on if i != ref]
n = len(oth)


def amp(vv):
    a = np.zeros(A.N, complex)
    a[ref] = 1
    a[oth] = np.exp(1j * vv)
    return a


# УБЛ в сечении плоскости отклонения: запрет «дуги» главного лепестка через нормаль
def sll1d(y, t):
    # y over X in [-90,90], main lobe: contiguous >= pk-3 containing t, plus monotonic descent both sides
    m = abs(X) <= 90; x = X[m]; y = y[m]; pk = y.max()
    c = int(np.argmin(abs(x - t)))
    if y[c] < pk - 3: return 0.0
    j = c
    while j > 0 and y[j-1] >= pk-3: j -= 1
    while j > 0 and y[j-1] <= y[j] + 0.1: j -= 1
    k = c
    while k < len(y)-1 and y[k+1] >= pk-3: k += 1
    while k < len(y)-1 and y[k+1] <= y[k] + 0.1: k += 1
    rest = np.r_[y[:j], y[k+1:]]
    return float(rest.max() - pk) if len(rest) else -99


_RNG = np.random.default_rng(7)
ERR = [np.ones(A.N)] + [np.exp(1j * np.radians(_RNG.normal(0, 5, A.N))) * 10 ** (_RNG.normal(0, 0.3, A.N) / 20) for _ in range(int(os.environ.get("NERR", "6")))]
def ev(vv, t, ph0, ip, e=None):
    aa = steer(A.pos, amp(vv), t, ph0) * (1 if e is None else e)
    sl, wm, pt = -99.0, 99.0, 0.0
    it, jp = np.argmin(abs(TH - t)), np.argmin(abs(PH - ph0))
    for f in FR:
        D = pattern(A, aa, f)
        w, *_ = wide_metrics(D, t, ph0, ip)
        sl, wm, pt = max(sl, sll_strict(D, t, ph0), sll1d(cut(D, ip), t), cone_sll(D, t, ph0)), min(wm, w if w > 0 else 0), max(pt, D[TH <= 90].max() - D[it, jp])
    return sl, wm, pt


def X0(t, pl):
    try:
        return np.radians(json.load(open(r"итог\perang4_%s_%s_%g.json" % (pp, NAME, W0), encoding="utf-8"))["res"]["%s%g" % (pl, t)]["ph"])
    except Exception:
        return np.zeros(n)
fn = r"итог\perang5_%s_%s_%g.json" % (pp, NAME, W0)
import os
out = json.load(open(fn, encoding="utf-8"))["res"] if os.path.exists(fn) else {}   # дописываем к уже посчитанным углам
for t in ANG:
    for pl, (ph0, ip) in ([("E", PLANES["E"])] if t == 0 else PLANES.items()):
        t0 = time.time()
        s0, w0, p0 = ev(np.zeros(n), t, ph0, ip)
        J = lambda vv: (lambda s, w, p: s + 3.0 * max(0.0, W0 - w) + 10.0 * max(0.0, p - PT))(*ev(vv, t, ph0, ip)) + 0.5 * np.mean([ev(vv, t, ph0, ip, e)[0] for e in ERR[1:]])
        dd = differential_evolution(J, [(-np.pi, np.pi)] * n, popsize=max(8, 90 // n), maxiter=50, tol=0, seed=3,
                                    polish=False, x0=X0(t, pl), updating="immediate")
        s1, w1, p1 = ev(dd.x, t, ph0, ip)
        out["%s%g" % (pl, t)] = {"sll0": s0, "W00": w0, "sll": s1, "W": w1, "point0": p0, "point": p1, "ph": np.degrees(dd.x).round(1).tolist()}
        print("%s %s W0=%g %s%g: линейная фаза УБЛ %.1f дБ (ширина %.0f°, спад на θ0 %.1f) -> своя таблица УБЛ %.1f дБ (ширина %.0f°, спад на θ0 %.1f) [%.0f с]"
              % (pp, NAME, W0, pl, t, s0, w0, p0, s1, w1, p1, time.time() - t0), flush=True)
        json.dump({"pp": pp, "set": NAME, "W0": W0, "res": out}, open(fn, "w", encoding="utf-8"), ensure_ascii=False)
