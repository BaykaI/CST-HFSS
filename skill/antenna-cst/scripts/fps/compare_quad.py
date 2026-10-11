# -*- coding: utf-8 -*-
"""Квадрант 1:16 в CST (quad_feed.py) против сетевой модели (ответвители cA/cB/cC, изгибы и скрутки идеальные)."""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\fps")
sys.path.insert(0, r"C:\WORK\viv")
from channel import load
from taylor import taylor

tag = sys.argv[1] if len(sys.argv) > 1 else "quadF"
FQ = np.array([13.5, 14.25, 15.0])
d = json.load(open(r"C:\WORK\fps\out\%s.json" % tag))
f = np.array(d["f"])
ki = [int(np.argmin(abs(f - q))) for q in FQ]
band = (f >= 13.5) & (f <= 15.0)
S = lambda k: np.array([complex(*z) for z in d[k]])
s11 = S("S1,1")
out = np.array([S("S%d,1" % (2 + p)) for p in range(16)])          # [16, nf]; p = 4*rx + ry


def tee(tag_):
    _, T, pm = load(tag_, FQ)
    order = [pm.index((p, 1)) for p in (1, 2, 3)]
    return T[:, order][:, :, order]


def tree_t(TA, TB, TC):
    """Передача 1:4 (без переотражений между ступенями): ранги 0..3."""
    return np.stack([TA[:, 1, 0] * TB[:, 1, 0], TA[:, 1, 0] * TB[:, 2, 0], TA[:, 2, 0] * TC[:, 1, 0],
                     TA[:, 2, 0] * TC[:, 2, 0]], 1)


_s = sys.argv[2] if len(sys.argv) > 2 else ""       # "4" - 4-шлейфные ответвители
import os
_ct = os.environ.get("CPL_TAGS", "").split(",") if os.environ.get("CPL_TAGS") else ["cA" + _s, "cB" + _s, "cC" + _s]
TA, TB, TC = tee(_ct[0] + "_full"), tee(_ct[1] + "_full"), tee(_ct[2] + "_full")
tx = tree_t(TA, TB, TC)
net = np.array([tx[:, rx] * tx[:, ry] for rx in range(4) for ry in range(4)])   # [16, 3]
w = np.array(taylor(8, 25, 4))[4:]
tw = np.array([w[rx] * w[ry] for rx in range(4) for ry in range(4)])
print("квадрант %s: |S11| макс %.1f дБ (13.5-15), суммарная передача %.2f / %.2f / %.2f дБ"
      % (tag, 20 * np.log10(abs(s11[band])).max(),
         *[10 * np.log10((abs(out[:, i]) ** 2).sum()) for i in ki]))
for j, (q, i) in enumerate(zip(FQ, ki)):
    a3 = 20 * np.log10(abs(out[:, i]) / tw)
    an = 20 * np.log10(abs(net[:, j]) / tw)
    a3 -= a3.mean()
    an -= an.mean()
    dph = np.degrees(np.angle(out[:, i] / net[:, j]))
    dph -= np.degrees(np.angle(np.mean(np.exp(1j * np.radians(dph)))))
    print(" %.2f ГГц: ошибка амплитуды отн. Тейлора CST σ=%.2f (макс %.2f) дБ | сеть σ=%.2f дБ | CST-сеть: ампл. σ=%.2f дБ, "
          "фаза σ=%.1f° (размах %.1f°)" % (q, a3.std(), abs(a3).max(), an.std(), (a3 - an).std(), dph.std(),
                                          dph.max() - dph.min()))
