# -*- coding: utf-8 -*-
"""Двусторонняя ДН РЛС (передача × приём, в дБ — сумма): широкий луч на передаче, разные наборы на приёме.
Строгий УБЛ и ширина по уровню −3 дБ двусторонней ДН на ±20°, худшее по 33/34/35 ГГц -> итог/twoway.json"""
import json
import numpy as np
from synth import Array, steer, FR
from wide_lib import pattern
from strict_lib import sll_strict
from scan_study import wide_metrics, PLANES

A = Array("pp_hex37_d7p2_G")
r = np.hypot(*A.pos.T)
R = json.load(open(r"итог\perang_pp_hex37_d7p2_G_c7_20.json", encoding="utf-8"))["res"]
on7 = np.where(r < 7.5)[0]
ref = on7[np.argmin(r[on7])]
oth = [i for i in on7 if i != ref]


def a7(key):
    a = np.zeros(A.N, complex)
    a[on7] = 1
    if key in R:
        a[oth] = np.exp(1j * np.radians(R[key]["ph"]))
    return a


def aset(m):
    a = np.zeros(A.N, complex)
    a[m] = 1
    return a


VAR = {"7 табл. / 7 табл.": ("tab", "tab"), "7 лин. / 7 лин.": ("lin7", "lin7"), "7 табл. / 19 лин.": ("tab", "c19"),
       "7 табл. / 37 лин.": ("tab", "c37"), "7 лин. / 19 лин.": ("lin7", "c19")}


def amp(kind, key):
    return {"tab": lambda: a7(key), "lin7": lambda: aset(r < 7.5), "c19": lambda: aset(r < 15), "c37": lambda: aset(r < 99)}[kind]()


out = {}
for name, (tx, rx) in VAR.items():
    res = {}
    for t in (0, 5, 10, 15, 20):
        for pl, (ph0, ip) in ([("E", PLANES["E"])] if t == 0 else PLANES.items()):
            key = "%s%d" % (pl, t)
            s1, s2, w1, w2 = -99, -99, 99, 99
            for f in FR:
                Dt = pattern(A, steer(A.pos, amp(tx, key), float(t), ph0), f)
                Dr = pattern(A, steer(A.pos, amp(rx, key), float(t), ph0), f)
                D2 = Dt + Dr - Dr.max()                         # двусторонняя, нормировка не влияет на уровни
                s1 = max(s1, sll_strict(Dt, float(t), ph0))
                s2 = max(s2, sll_strict(D2, float(t), ph0))
                w1 = min(w1, wide_metrics(Dt, float(t), ph0, ip)[0])
                w2 = min(w2, wide_metrics(D2, float(t), ph0, ip)[0])
            res[key] = [round(s1, 1), round(w1), round(s2, 1), round(w2)]
    out[name] = res
    worst = max(v[2] for v in res.values())
    print("%-20s двусторонний УБЛ худший %.1f дБ; ширина 2-ст. %d…%d° (передача %d…%d°)" % (
        name, worst, min(v[3] for v in res.values()), max(v[3] for v in res.values()),
        min(v[1] for v in res.values()), max(v[1] for v in res.values())), flush=True)
json.dump(out, open(r"итог\twoway.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
