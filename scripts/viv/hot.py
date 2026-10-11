# -*- coding: utf-8 -*-
"""Нагрев при управлении потоком: диапазон ФВ сжимается до (1-ε)·ADV_MAX, элементы сверх - упираются (насыщение).
Смещение -Mr(T) общее (не влияет). Худший УБЛ по 4 лучам и 3 частотам, мелкая сетка."""
import math, os, sys
import numpy as np
sys.argv = [sys.argv[0], "ph"]
exec(open(r"C:\WORK\viv\synth_check.py", encoding="utf-8").read().split("rng = np.random")[0])
X = np.load(r"C:\WORK\viv\work\synth_ph%s.npz" % os.environ.get("SYNTH_TAG", ""))
for eps in (0.0, 0.05, 0.10, 0.15):
    worst = []
    for b in ((0, 0), (30, 0), (30, 90), (30, 45)):
        sm.EXTRA.clear(); sm.EXTRA[b] = np.exp(1j * X["%d_%d" % b][:64])
        m, ma, uu, vv, t = sm.steer(*b)
        adv = np.array([float(sm._advF[1](mi)) for mi in m])
        cap = (1 - eps) * sm.ADV_MAX
        err = np.minimum(cap - adv, 0)             # недобор фазы у упёршихся
        for k in range(3):
            a0 = sm.network(m, ma, sm.Q["sum"], k)[0]
            worst.append(sll(a0 * np.exp(1j * sm.ADV_SIGN * err * (sm.FR[k] / sm.F0) ** 1.1), k)[0])
    print("%s ε=%2.0f%%: худший УБЛ %.1f дБ" % (os.environ.get("SYNTH_TAG", "") or "без qc", 100 * eps, max(worst)), flush=True)
