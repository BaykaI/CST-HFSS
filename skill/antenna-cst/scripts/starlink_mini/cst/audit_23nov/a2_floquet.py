# -*- coding: utf-8 -*-
"""Проверка 2: частоты появления высших мод Флоке для треугольной сетки; затухание первой высшей моды до порта."""
import math
import sys

import numpy as np

sys.dont_write_bytecode = True
C = 299.792458  # мм*ГГц


def recip(P):
    a1 = np.array([P, 0.0]); a2 = np.array([P / 2, P * math.sqrt(3) / 2])
    M = np.array([a1, a2]).T
    B = 2 * np.pi * np.linalg.inv(M).T
    return B[:, 0], B[:, 1]


def onset(P, th, ph, nmax=3):
    """Возвращает отсортированный список (f, m, n) порогов распространения мод (m, n) != (0, 0)."""
    b1, b2 = recip(P)
    s = math.sin(math.radians(th)) * np.array([math.cos(math.radians(ph)), math.sin(math.radians(ph))])
    c2 = math.cos(math.radians(th)) ** 2
    out = []
    for m in range(-nmax, nmax + 1):
        for n in range(-nmax, nmax + 1):
            if m == 0 and n == 0:
                continue
            G = m * b1 + n * b2
            sg = float(s @ G)
            k0 = (sg + math.sqrt(sg * sg + c2 * float(G @ G))) / c2      # kt = k0*s + G, |kt| = k0
            out.append((k0 * C / (2 * math.pi), m, n))
    return sorted(out)


def alpha(P, th, ph, f, m, n):
    """Постоянная затухания (Нп/мм) моды (m, n) в воздухе на частоте f; 0 если распространяется."""
    b1, b2 = recip(P)
    k0 = 2 * math.pi * f / C
    s = math.sin(math.radians(th)) * np.array([math.cos(math.radians(ph)), math.sin(math.radians(ph))])
    kt = k0 * s + (m * b1 + n * b2)
    v = float(kt @ kt) - k0 * k0
    return math.sqrt(v) if v > 0 else 0.0


for P in (12.3, 11.5):
    print("=== шаг %.1f мм, расстояние между рядами %.3f мм, c/d_ряд = %.3f ГГц ===" % (P, P * math.sqrt(3) / 2, C / (P * math.sqrt(3) / 2)))
    print("порог первой высшей моды Флоке, ГГц (в скобках индексы (m,n) и число мод с порогом ниже 15,5 ГГц)")
    print("theta\\phi " + "".join("%22s" % ("phi=%d" % p) for p in (0, 30, 60, 90)))
    for th in (0, 30, 45, 55, 60):
        row = "%8d " % th
        for ph in (0, 30, 60, 90):
            o = onset(P, th, ph)
            nb = sum(1 for q in o if q[0] < 15.5)
            row += "%22s" % ("%.2f (%d,%d) [%d]" % (o[0][0], o[0][1], o[0][2], nb))
        print(row)
    print("следующие пороги при theta=55, phi=90:", ["%.2f(%d,%d)" % q for q in onset(P, 55, 90)[:4]])
    print("следующие пороги при theta=55, phi=0 :", ["%.2f(%d,%d)" % q for q in onset(P, 55, 0)[:4]])
    # угол, при котором порог попадает на заданную частоту (плоскость вектора обратной решётки): sin(th) = c/(d f) - 1
    d = P * math.sqrt(3) / 2
    for f in (12.7, 14.0, 14.5, 15.0, 15.5):
        s = C / (d * f) - 1
        print("  f = %.1f ГГц: порог ДЛ в плоскости вектора обратной решётки при theta = %s" % (
            f, ("%.1f°" % math.degrees(math.asin(s))) if s <= 1 else "нет (>90°)"))
    # затухание первой высшей моды на высоте hair = 12 мм (порт Флоке), плоскость phi = 90
    print("затухание первой высшей моды (0,-1) на пути 12 мм до порта, theta=55, phi=90:")
    o = onset(P, 55, 90)[0]
    for f in (10.0, 10.7, 12.7, 14.0, 14.25, 14.5, 15.0, 15.25, 15.4, 15.5):
        a = alpha(P, 55, 90, f, o[1], o[2])
        print("  f = %5.2f ГГц: alpha = %.4f Нп/мм, за 12 мм %.1f дБ (туда-обратно %.1f дБ)%s" % (
            f, a, 8.686 * a * 12, 2 * 8.686 * a * 12, "  <- распространяется" if a == 0 else ""))
    print("то же при theta=55, phi=0 (мода %s):" % (onset(P, 55, 0)[0][1:],))
    o = onset(P, 55, 0)[0]
    for f in (14.5, 15.5):
        a = alpha(P, 55, 0, f, o[1], o[2])
        print("  f = %5.2f ГГц: за 12 мм %.1f дБ" % (f, 8.686 * a * 12))
    print("по нормали (мода (0,1)):")
    for f in (14.5, 15.5):
        a = alpha(P, 0, 0, f, 0, 1)
        print("  f = %5.2f ГГц: за 12 мм %.1f дБ" % (f, 8.686 * a * 12))
    print()
