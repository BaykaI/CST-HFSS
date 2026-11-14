# -*- coding: utf-8 -*-
"""Анализ гибридной решётки по покомпонентному расчёту CST.
  python hyb_analyze.py <pp>  -> итог/hyb_<pp>.json
Узкий луч — крест (элементы с конусным излучателем) и вся решётка; широкий луч — подрешётка 2×2 с головкой
(для А — угол x>0, y>0; для Б — центр); ширина по −3 дБ в плоскости сканирования и строгий УБЛ при θ0 = 0…30° через 2°.
Сравнение ДН излучателя с головкой в составе гибрида и в однородной решётке 6×6."""
import json
import sys

import numpy as np

from synth import Array, steer, TH, FR
from wide_lib import pattern
from strict_lib import sll_strict
from scan_study import wide_metrics, PLANES

pp = sys.argv[1]
A = Array(pp)
sp = json.load(open(r"specs\%s.json" % pp, encoding="utf-8"))
typ = {(round(x, 2), round(y, 2)): t for (x, y, *_), t in zip(sp["layout"], sp["etype"])}
isD = np.array([typ[(round(x, 2), round(y, 2))] == "D" for x, y in A.pos])
x, y = A.pos[:, 0], A.pos[:, 1]
sub = isD & (x > 0) & (y > 0) if isD.sum() > 4 else isD
out = {"pp": pp, "N": A.N, "nD": int(isD.sum())}


def sweep(mask, label, angs=range(0, 31, 2)):
    res = {}
    for pl, (ph0, ip) in PLANES.items():
        rows = []
        for t in angs:
            a = steer(A.pos, mask.astype(float), float(t), ph0)
            Ws, Ss, Ds = [], [], []
            for f in FR:
                Dp = pattern(A, a, f)
                W, s, dip, rp, Dt = wide_metrics(Dp, float(t), ph0, ip)
                Ws.append(W)
                Ss.append(sll_strict(Dp, float(t), ph0))
                Ds.append(Dt)
            vs = A.vswr(np.where(mask, a, 1e-6))
            rows.append({"th0": t, "W": min(Ws), "sll": max(Ss), "D": float(np.mean(Ds)), "vswr": vs})
        sec = 0
        for r in rows:
            if r["sll"] > -10.0:
                break
            sec = r["th0"]
        res[pl] = {"rows": rows, "sector": sec}
        print("%-28s %s: сектор (УБЛ ≤ −10) %2d°; " % (label, pl, sec) +
              " ".join("%d°:%.0f°/%.1f" % (r["th0"], r["W"], r["sll"]) for r in rows[::5]), flush=True)
    return res


out["narrow_cross"] = sweep(~isD, "узкий: крест")
out["narrow_all"] = sweep(np.ones(A.N, bool), "узкий: все элементы")
out["wide_sub"] = sweep(sub, "широкий: подрешётка 2×2")
# ДН излучателя с головкой в гибриде против однородной 6×6 (центральный элемент подрешётки), 34 ГГц, H и E
ref = Array("pp_g36_d7p2_D")
i = int(np.argmax(np.where(sub, -np.hypot(x - 3.6, y - 3.6), -1e9)))
j = int(np.argmin(np.hypot(ref.pos[:, 0] - x[i], ref.pos[:, 1] - y[i])))
cmp = {}
for nm, arr, k in (("гибрид", A, i), ("однородная", ref, j)):
    e = np.zeros(arr.N, complex)
    e[k] = 1
    Dp = pattern(arr, e, "34")
    cmp[nm] = {"D0": float(Dp[0, 0]), "H": Dp[:91, 0].round(2).tolist(), "E": Dp[:91, 30].round(2).tolist()}
    print("ДН элемента с головкой (%s): КНД по нормали %.1f дБи, под 20° в H %.1f, под 40° %.1f" % (
        nm, Dp[0, 0], Dp[20, 0] - Dp[0, 0], Dp[40, 0] - Dp[0, 0]))
out["element_cmp"] = cmp
json.dump(out, open(r"итог\hyb_%s.json" % pp, "w", encoding="utf-8"), ensure_ascii=False)
