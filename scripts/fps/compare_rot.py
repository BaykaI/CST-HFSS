# -*- coding: utf-8 -*-
"""Сердцевина с поворотом поляризации (пластины одного знака, x->y) против взаимной (x->x)."""
import json

import numpy as np

FQ = (13.5, 14.25, 15.0)
REC = r"C:\WORK\fps\out\core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f.json"
ROT = r"C:\WORK\fps\out\rot_m%s.json"


def get(path, key):
    d = json.load(open(path))
    f = np.array(d["f"])
    return f, np.array([complex(*z) for z in d[key]])


res = {}
for m, mt in ((1.0, "1"), (0.0, "0"), (-1.0, "-1")):
    f, rx = get(REC % m, "S2(1),1(1)")
    _, rr = get(REC % m, "S1(1),1(1)")
    _, ox = get(ROT % mt, "S2(2),1(1)")        # x -> y
    _, oy = get(ROT % mt, "S2(1),1(2)")        # y -> x (рабочий вход каналов: E || y)
    _, oback = get(ROT % mt, "S1(2),2(1)")     # обратно x -> y
    _, oc = get(ROT % mt, "S2(1),1(1)")        # остаток x -> x (кросс)
    _, or11 = get(ROT % mt, "S1(2),1(2)")      # отражение для входа y
    res[m] = (rx, oy)
    band = (f >= 13.5) & (f <= 15)
    ki = [int(np.argmin(abs(f - q))) for q in FQ]
    print("m=%+.0f | |S21| взаимн. %s | y->x %s дБ | |S11| макс взаимн. %.1f, поворотн. %.1f | кросс %.1f | "
          "невзаимн. y->x vs x->y обратно: %s°" % (
              m, " ".join("%.2f" % (20 * np.log10(abs(rx[i]))) for i in ki),
              " ".join("%.2f" % (20 * np.log10(abs(oy[i]))) for i in ki),
              20 * np.log10(abs(rr[band])).max(), 20 * np.log10(abs(or11[band])).max(),
              20 * np.log10(abs(oc[band])).max(),
              " ".join("%.1f" % np.degrees(np.angle(oy[i] / oback[i])) for i in ki)))
for m in (0.0, -1.0):
    a = np.degrees(np.unwrap(np.angle(res[m][0] / res[1.0][0])))
    b = np.degrees(np.unwrap(np.angle(res[m][1] / res[1.0][1])))
    print("управление m=%+.0f отн. +1: взаимн. %s | поворотн. %s" % (
        m, " ".join("%.1f" % a[i] for i in ki), " ".join("%.1f" % b[i] for i in ki)))
