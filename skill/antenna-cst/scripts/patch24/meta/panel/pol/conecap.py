# -*- coding: utf-8 -*-
"""Потолок КЭ в конусе 45: из реального поля убираем гармонику L(+1) (ошибка КП на оси) и, дополнительно,
ослабляем L(-1) (несовпадение E/H) на 3 и 6 дБ. Худший КЭ по phi."""
import sys
import numpy as np
for tag in sys.argv[1:]:
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
    th, ph = d["theta"], d["phi"]; ng = int(d["ng"]); fq = d["ff_freqs"]
    sel = (np.arange(len(th)) < ng) & (np.abs(th - 45) < 1e-6)
    p = np.radians(ph[sel])
    rows = {k: [] for k in ("как есть", "без ошибки на оси", "+ E/H -3 дБ", "+ E/H -6 дБ", "+ без монополя")}
    for k in range(len(fq)):
        Et, Ep = d["Et"][k, sel], d["Ep"][k, sel]
        ER, EL = (Et + 1j * Ep) / np.sqrt(2), (Et - 1j * Ep) / np.sqrt(2)
        Lp1 = np.mean(EL * np.exp(-1j * p)); Lm1 = np.mean(EL * np.exp(1j * p))
        L0 = np.mean(EL); R0 = np.mean(ER)
        def ke(a, b):
            return ((np.abs(a) - np.abs(b)) / (np.abs(a) + np.abs(b))).min()
        rows["как есть"].append(ke(ER, EL))
        EL1 = EL - Lp1 * np.exp(1j * p)
        rows["без ошибки на оси"].append(ke(ER, EL1))
        rows["+ E/H -3 дБ"].append(ke(ER, EL1 - (1 - 10 ** (-3 / 20)) * Lm1 * np.exp(-1j * p)))
        rows["+ E/H -6 дБ"].append(ke(ER, EL1 - (1 - 10 ** (-6 / 20)) * Lm1 * np.exp(-1j * p)))
        rows["+ без монополя"].append(ke(ER - R0, EL1 - L0))
    print(tag)
    print("  f                  : " + " ".join("%5.3f" % x for x in fq))
    for k, v in rows.items():
        print("  %-19s: " % k + " ".join("%5.2f" % x for x in v))
