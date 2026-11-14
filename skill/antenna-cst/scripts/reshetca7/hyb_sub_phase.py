# -*- coding: utf-8 -*-
"""Гибрид А: подбор трёх фаз угловой подрешётки 2×2 (поправка к линейному набегу), чтобы широкий луч дольше держал строгий
УБЛ ≤ −10 дБ при отклонении. Перебор фаз сеткой 15°; для каждой — наибольший сектор (E, H, диагональ, 33–35 ГГц)."""
import itertools
import json
import numpy as np
from synth import Array, steer, FR
from wide_lib import pattern
from strict_lib import sll_strict
from scan_study import wide_metrics, PLANES

A = Array("pp_hA_d7p2")
sp = json.load(open(r"specs\pp_hA_d7p2.json", encoding="utf-8"))
typ = {(round(x, 2), round(y, 2)): t for (x, y, *_), t in zip(sp["layout"], sp["etype"])}
isD = np.array([typ[(round(x, 2), round(y, 2))] == "D" for x, y in A.pos])
x, y = A.pos[:, 0], A.pos[:, 1]
sub = np.where(isD & (x > 0) & (y > 0))[0]
print("подрешётка:", A.pos[sub].tolist())


def sector(ph, fs=("34",), step=4):
    a0 = np.zeros(A.N, complex)
    a0[sub] = np.exp(1j * np.radians(ph))
    sec = 99
    Wmin = 99
    for pl, (ph0, ip) in PLANES.items():
        s_pl = 0
        for t in range(0, 31, step):
            a = steer(A.pos, a0, float(t), ph0)
            ok = True
            for f in fs:
                D = pattern(A, a, f)
                W, _, dip, _, _ = wide_metrics(D, float(t), ph0, ip)
                if sll_strict(D, float(t), ph0) > -10 or W == 0:
                    ok = False
                    break
                Wmin = min(Wmin, W)
            if not ok:
                break
            s_pl = t
        sec = min(sec, s_pl)
    return sec, Wmin


base = sector([0, 0, 0, 0], FR, 2)
print("одинаковые фазы: сектор %d°, мин. ширина %.0f°" % base)
best = (base[0], [0, 0, 0, 0])
for p in itertools.product(range(-90, 91, 15), repeat=3):
    ph = [0, *p]
    s, w = sector(ph)
    if s > best[0]:
        best = (s, ph)
s, w = sector(best[1], FR, 2)
print("лучшие фазы %s: сектор %d°, мин. ширина %.0f° (33–35 ГГц)" % (best[1], s, w))
json.dump({"base": base, "best_ph": best[1], "best": [s, w]}, open(r"итог\hyb_sub_phase.json", "w", encoding="utf-8"))
