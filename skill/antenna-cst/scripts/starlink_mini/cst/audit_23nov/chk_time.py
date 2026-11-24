# -*- coding: utf-8 -*-
"""Знак временной зависимости в данных CST: при e^{+jωt} фаза передачи убывает с частотой (положительная групповая задержка),
отражение обходит диаграмму по часовой стрелке. Нужно для согласованности с моделью цепи (S21 линии = e^{-jθ})."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post
r2 = np.sqrt(2)
for tag in sys.argv[1:]:
    z, m = post.load(tag); f = z["f"]
    o, _ = post.analyze(tag)
    TE = np.array([post.fl(z, 1, k + 1) for k in range(4)]); TM = np.array([post.fl(z, 2, k + 1) for k in range(4)])
    vA = np.array([1, -1, 0, 0]) / r2
    t = vA @ TE if np.mean(abs(vA @ TE) ** 2) > np.mean(abs(vA @ TM) ** 2) else vA @ TM
    ph = np.unwrap(np.angle(t))
    gd = -np.gradient(ph, 2 * np.pi * f)          # нс
    g = o["s11"]
    # площадь, заметаемая Г: знак суммы Im(conj(Г_i) Г_{i+1}) (минус = по часовой)
    area = np.sum(np.imag(np.conj(g[:-1]) * g[1:]))
    hair = m["params"]["hair"]; ztop = m["z"]["ztop"]
    print("%s: групповая задержка передачи в моду Флоке: средняя %.4f нс, мин %.4f, макс %.4f (воздух %.1f мм + стек ~%.1f мм дают не меньше %.3f нс); обход Г(f): %s (сумма %.3f)" % (
        tag, gd.mean(), gd.min(), gd.max(), hair, ztop, (hair + ztop) / 299.79, "по часовой" if area < 0 else "против часовой", area))
