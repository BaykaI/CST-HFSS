# -*- coding: utf-8 -*-
"""Ширина главного лепестка по уровню −3 дБ (линейная интерполяция) в E- (φ = 90°) и H- (φ = 0°) плоскостях по
полноволновым ДН -> итог/bw.json {имя расчёта: {f: {"E": град, "H": град}}}. Для отклонённого луча ширина берётся
в плоскости отклонения вокруг максимума сечения."""
import json
import os

import numpy as np

from metrics import W, TH, PH

HERE = os.path.dirname(os.path.abspath(__file__))
FR = ("33", "34", "35")
X = np.r_[-TH[::-1][:-1], TH]


def have(n):
    return os.path.exists(os.path.join(W, n + "_out", "summary.json"))


def cuts(name, f):
    S = json.load(open("%s/%s_out/summary.json" % (W, name), encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    ph = np.radians(PH)[None, :]
    P = abs(Et * np.sin(ph) + Ep * np.cos(ph)) ** 2
    out = {}
    for nm, phc in (("H", 0), ("E", 90)):
        ip, io = int(round(phc / 3)) % len(PH), int(round((phc + 180) / 3)) % len(PH)
        out[nm] = 10 * np.log10(np.r_[P[::-1, io][:-1], P[:, ip]] + 1e-30)
    return out


def width(y):
    m = (abs(X) <= 90)
    k0 = int(np.argmax(np.where(m, y, -1e9)))
    t = y[k0] - 3
    j = k0
    while j > 0 and y[j - 1] > t:
        j -= 1
    k = k0
    while k < len(y) - 1 and y[k + 1] > t:
        k += 1
    xl = X[j - 1] + (t - y[j - 1]) / (y[j] - y[j - 1]) * (X[j] - X[j - 1])
    xr = X[k] + (t - y[k]) / (y[k + 1] - y[k]) * (X[k + 1] - X[k])
    return float(xr - xl)


names = set()
D2 = json.load(open(os.path.join(HERE, "article", "data2.json"), encoding="utf-8"))
for d in D2["designs"]:
    for s in ("", "_E20", "_H20"):
        names.add(d["base"] + s)
for p in os.listdir(W):
    if p.endswith("_out") and (p.startswith("v_") or p.startswith("g25_d8_S_") or p.startswith("opt_")):
        n = p[:-4]
        if not n.endswith("_D20"):
            names.add(n)
res = {}
for n in sorted(names):
    if not have(n):
        continue
    try:
        r = {}
        for f in FR:
            c = cuts(n, f)
            r[f] = {pl: round(width(c[pl]), 2) for pl in ("E", "H")}
        res[n] = r
    except Exception as e:  # noqa: BLE001
        print("пропуск", n, e)
json.dump(res, open(os.path.join(HERE, "итог", "bw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print(len(res), {k: res[k]["34"] for k in ("g25_d8_S", "p20T_d8_S", "g32_d6p8_S", "g25_d8_S_H20") if k in res})
