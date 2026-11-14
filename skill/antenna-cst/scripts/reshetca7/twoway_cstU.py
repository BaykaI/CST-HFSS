# -*- coding: utf-8 -*-
"""Двусторонняя ДН укороченного по полноволновым расчётам: передача — семёрка со своей таблицей, приём — та же семёрка или вся решётка (линейная фаза)."""
import json, numpy as np
from metrics import TH, PH
from strict_lib import sll_strict
from cone_check import cone_sll, pattern
PL = {"E": 90, "H": 0, "D": 45}
TX = {(20, "E"): "fw18a_E20", (20, "H"): "fw16_H20", (20, "D"): "fw19_D20",
      (10, "E"): "fw17_10_E10", (10, "H"): "fw17_10_H10", (10, "D"): "fw17_10_D10"}
up = TH <= 90
def norm(D): return D - D[up].max()
def width(D, t, p):
    # ширина по уровню −3 дБ в плоскости скана (по сечению φ0/φ0+180)
    j = int(round(p / 3)) % len(PH); j2 = (j + 60) % len(PH)
    y = np.r_[D[::-1, j2][:-1], D[:, j]][90:270]; x = np.arange(-89, 91)
    c = int(np.argmin(abs(x - t))); lv = y.max() - 3; a = b = c
    while a > 0 and y[a - 1] >= lv: a -= 1
    while b < len(y) - 1 and y[b + 1] >= lv: b += 1
    return float(b - a)
out = {}
for (t, pl), tx in TX.items():
    for rxk, rx in (("7/7", tx), ("7/37", "fw22_U_n%s%d" % (pl, t))):
        sl, cn, W = -99, -99, 99
        for f in ("33", "34", "35"):
            D2 = norm(pattern(tx, f)) + norm(pattern(rx, f))
            sl = max(sl, sll_strict(D2, t, PL[pl])); cn = max(cn, cone_sll(D2, t, PL[pl], 35 if rxk == "7/7" else 20)); W = min(W, width(D2, t, PL[pl]))
        out["%s%d %s" % (pl, t, rxk)] = {"sll": sl, "cone": cn, "W": W}
        print("%s %d° %s: двусторонний УБЛ %.1f дБ (вне конуса %.1f), ширина %.0f°" % (pl, t, rxk, sl, cn, W))
json.dump(out, open(r"итог\twoway_cst_U.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
