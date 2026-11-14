# -*- coding: utf-8 -*-
"""Таблица фаз широкого луча семёрки: строгий УБЛ (полусфера) и УБЛ в сечении плоскости отклонения (1D, тот же
принцип: область выше −3 дБ вокруг θ0 + монотонный спуск), уровень по нормали; худшее по 33/34/35 ГГц.
Линейная фаза (lin) и своя таблица (tab, итог/perang2_…) -> paper/perang_inplane.json: [строгий, в сечении, по нормали]"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); os.chdir(os.path.join(HERE, "..")); sys.path.insert(0, os.path.join(HERE, ".."))
from synth import Array, steer, FR, TH, PH
from wide_lib import pattern, cut, X
from strict_lib import sll_strict
from scan_study import PLANES
A = Array("pp_hex37_d7p2_G"); r = np.hypot(*A.pos.T)
on7 = np.where(r < 7.5)[0]; ref = on7[np.argmin(r[on7])]; oth = [i for i in on7 if i != ref]
R2 = json.load(open(r"итог\perang2_pp_hex37_d7p2_G_c7_20.json", encoding="utf-8"))["res"]
def a7(ph):
    a = np.zeros(A.N, complex); a[on7] = 1
    if ph is not None: a[oth] = np.exp(1j*np.radians(ph))
    return a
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
out = {}
for key in R2:
    pl, t = key[0], float(key[1:]); ph0, ip = PLANES[pl]
    row = {}
    for nm, ph in (("lin", None), ("tab", R2[key]["ph"])):
        s1, s3, zen = -99, -99, -99
        for f in FR:
            D = pattern(A, steer(A.pos, a7(ph), t, ph0), f)
            pk = D[TH <= 90].max()
            s1 = max(s1, sll1d(cut(D, ip), t)); s3 = max(s3, sll_strict(D, t, ph0)); zen = max(zen, D[0,0]-pk)
        row[nm] = (round(s3,1), round(s1,1), round(zen,1))
    out[key] = row
    print(key, "strict3D lin %.1f tab %.1f | in-plane lin %.1f tab %.1f | normal lin %.1f tab %.1f" % (row["lin"][0], row["tab"][0], row["lin"][1], row["tab"][1], row["lin"][2], row["tab"][2]))
json.dump(out, open(r"paper\perang_inplane.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
