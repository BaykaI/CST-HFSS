# -*- coding: utf-8 -*-
"""Инженерный расчёт печатной ЛПА по Кэррелу (Carrel 1961, Balanis гл. 11.4) для X-диапазона.
  lpda_calc.py [tau sigma]   (python 3.12) -> печать таблицы, design.json"""
import json
import math
import sys
from pathlib import Path

C0 = 299.792458                     # мм*ГГц
F1, F2 = 8.75, 11.25                # рабочая полоса ТЗ, ГГц (25 % от 10 ГГц)
EPS, H = 3.55, 0.508                # RO4003C 0,508 мм
_A = sys.argv[1:] if __name__ == "__main__" else []
TAU = float(_A[0]) if len(_A) > 0 else 0.90
SIG = float(_A[1]) if len(_A) > 1 else 0.16


def design(tau=TAU, sig=SIG, f1=F1, f2=F2, eps_d=None):
    """Возвращает словарь с параметрами Кэррела и размерами элементов (мм)."""
    alpha = math.atan((1 - tau) / (4 * sig))                         # половина угла раскрыва
    B = f2 / f1
    Bar = 1.1 + 7.7 * (1 - tau) ** 2 / math.tan(alpha)               # ширина активной области
    Bs = B * Bar
    N = 1 + math.log(Bs) / math.log(1 / tau)
    Nint = math.ceil(N)
    # эффективная проницаемость для печатного диполя на тонкой подложке (полоска на границе раздела,
    # подложка тонкая: часть поля в воздухе с обеих сторон) - оценка, уточняется моделированием
    if eps_d is None:
        eps_d = 1 + (EPS - 1) * 0.22
    lam_max = C0 / f1 * Bar ** 0.5 / math.sqrt(eps_d)               # запас по нижней частоте ~ sqrt(Bar)
    L1 = lam_max / 2
    L = [L1 * tau ** k for k in range(Nint)]
    R = [l / (2 * math.tan(alpha)) for l in L]                       # расстояния от вершины
    d = [R[k] - R[k + 1] for k in range(Nint - 1)]
    return dict(tau=tau, sig=sig, alpha_deg=math.degrees(alpha), B=B, Bar=Bar, Bs=Bs, N=N, Nint=Nint,
                eps_d=eps_d, L=L, R=R, d=d, Lboom=R[0] - R[-1])


def zfeed_needed(Rin, sig, tau, Za):
    """Волновое сопротивление фидера-штанги Z0 для заданного входного Rin (Кэррел):
       Rin = Z0 / sqrt(1 + Z0 / (4 sig' Za)),  sig' = sig / sqrt(tau)."""
    sp = sig / math.sqrt(tau)
    # решение квадратного уравнения Z0^2 - Rin^2 Z0 / (4 sp Za) - Rin^2 = 0
    a = Rin ** 2 / (4 * sp * Za)
    return (a + math.sqrt(a * a + 4 * Rin ** 2)) / 2


def za_dipole(L_over_d):
    """Среднее волновое сопротивление диполя Za = 120 (ln(L/d) - 2,25)."""
    return 120 * (math.log(L_over_d) - 2.25)


def z_ps(w, h=H, eps=EPS):
    """Двухсторонняя симметричная полосковая линия (полоски w друг над другом через h):
       Z = 2 * Z_мпл(w, h/2) (Хаммерстад)."""
    hh = h / 2
    u = w / hh
    ee = (eps + 1) / 2 + (eps - 1) / 2 * (1 + 12 / u) ** -0.5
    if u <= 1:
        z = 60 / math.sqrt(ee) * math.log(8 / u + u / 4)
    else:
        z = 120 * math.pi / math.sqrt(ee) / (u + 1.393 + 0.667 * math.log(u + 1.444))
    return 2 * z


if __name__ == "__main__":
    D = design()
    print("tau %.3f sigma %.3f alpha %.2f град, B %.3f, Bar %.3f, Bs %.3f, N %.2f -> %d" % (
        D["tau"], D["sig"], D["alpha_deg"], D["B"], D["Bar"], D["Bs"], D["N"], D["Nint"]))
    print("eps_d %.2f, длина штанги %.1f мм" % (D["eps_d"], D["Lboom"]))
    for k, (l, r) in enumerate(zip(D["L"], D["R"]), 1):
        print("  %2d  L = %6.2f мм  R = %6.2f мм" % (k, l, r))
    w_el = 0.8
    Za = za_dipole(sum(D["L"]) / len(D["L"]) / (w_el / 2))           # эквивалентный диаметр полоски d = w/2
    Z0 = zfeed_needed(50.0, D["sig"], D["tau"], Za)
    print("Za %.0f Ом -> нужное Z0 фидера %.1f Ом для Rin 50 Ом" % (Za, Z0))
    for w in (0.4, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0):
        print("  штанга w %.1f мм: Z0 = %.1f Ом" % (w, z_ps(w)))
    D.update(Za=Za, Z0=Z0, w_el=w_el)
    json.dump(D, open(Path(__file__).with_name("design.json"), "w"), indent=1, ensure_ascii=False)
