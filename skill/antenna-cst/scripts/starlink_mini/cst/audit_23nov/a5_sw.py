# -*- coding: utf-8 -*-
"""Проверка 3: поверхностная волна TM0 (и TE) многослойного стека над землёй, условие ослепления, запас по частоте."""
import math
import sys

import numpy as np
from scipy.optimize import brentq

sys.dont_write_bytecode = True
C = 299.792458


def tm_res(n, f, layers):
    """Функция поперечного резонанса TM: Im-часть (Z_вниз + Z_вверх) на верхней границе стека; n = β/k0 > 1."""
    k0 = 2 * math.pi * f / C
    Z = 0j   # PEC
    for eps, h in layers:
        kz = np.sqrt(complex(eps - n * n)) * k0
        Zi = kz / eps                     # в единицах 1/(ω ε0)
        t = np.tan(kz * h)
        Z = Zi * (Z + 1j * Zi * t) / (Zi + 1j * Z * t)
    a0 = math.sqrt(n * n - 1) * k0
    Zair = -1j * a0                       # kz0 = -j a0
    return (Z + Zair).imag


def te_res(n, f, layers):
    k0 = 2 * math.pi * f / C
    Z = 0j
    for eps, h in layers:
        kz = np.sqrt(complex(eps - n * n)) * k0
        Zi = 1.0 / kz                     # в единицах ω μ0
        t = np.tan(kz * h)
        Z = Zi * (Z + 1j * Zi * t) / (Zi + 1j * Z * t)
    a0 = math.sqrt(n * n - 1) * k0
    Zair = 1.0 / (-1j * a0)
    return (Z + Zair).imag


def roots(fun, f, layers, nmax):
    xs = np.linspace(1.0 + 1e-7, nmax - 1e-7, 4000)
    v = np.array([fun(x, f, layers) for x in xs])
    out = []
    for i in range(len(xs) - 1):
        if np.isfinite(v[i]) and np.isfinite(v[i + 1]) and v[i] * v[i + 1] < 0 and abs(v[i]) < 1e3 and abs(v[i + 1]) < 1e3:
            out.append(brentq(fun, xs[i], xs[i + 1], args=(f, layers)))
    return out


def f_blind(P, th, ph, nfun, fl=8.0, fh=40.0):
    """Наименьшая частота, на которой |k0*s + G| = n(f)*k0 для какого-либо G (ослепление), и вектор G."""
    a1 = np.array([P, 0.0]); a2 = np.array([P / 2, P * math.sqrt(3) / 2])
    B = 2 * np.pi * np.linalg.inv(np.array([a1, a2]).T).T
    s = math.sin(math.radians(th)) * np.array([math.cos(math.radians(ph)), math.sin(math.radians(ph))])
    best = None
    for m in range(-2, 3):
        for q in range(-2, 3):
            if m == 0 and q == 0:
                continue
            G = m * B[:, 0] + q * B[:, 1]

            def g(f):
                k0 = 2 * math.pi * f / C
                kt = k0 * s + G
                return math.hypot(*kt) - nfun(f) * k0
            fs = np.linspace(fl, fh, 1500)
            vals = [g(x) for x in fs]
            for i in range(len(fs) - 1):
                if vals[i] > 0 >= vals[i + 1]:
                    r = brentq(g, fs[i], fs[i + 1])
                    if best is None or r < best[0]:
                        best = (r, m, q)
                    break
    return best


STACKS = {
    "best4 (o8_056): прокладка 1,157 eps 1,35; плёнка; соты 0,4; плёнка; соты 2,5; обтекатель 0,5 eps 3,0":
        [(1.35, 1.157), (3.2, 0.05), (1.35, 0.4), (3.2, 0.05), (1.35, 2.5), (3.0, 0.5)],
    "best3 (o7_040): прокладка 1,305 eps 2,4; соты 1,0; соты 2,5; обтекатель 1,0":
        [(2.4, 1.305), (3.2, 0.05), (1.35, 1.0), (3.2, 0.05), (1.35, 2.5), (3.0, 1.0)],
    "элемент 1 отчёта (o5_053): прокладка 0,67 eps 2,4; соты 1,05; соты 2,5; обтекатель 1,5":
        [(2.4, 0.67), (3.2, 0.05), (1.35, 1.05), (3.2, 0.05), (1.35, 2.5), (3.0, 1.5)],
    "номинал патента: прокладка 0,8 eps 2,4; соты 1,35; соты 2,5; обтекатель 1,5":
        [(2.4, 0.8), (3.2, 0.05), (1.35, 1.35), (3.2, 0.05), (1.35, 2.5), (3.0, 1.5)],
}

if __name__ == "__main__":
    for name, L in STACKS.items():
        H = sum(h for _, h in L)
        emax = max(e for e, _ in L)
        print("===", name, "| полная толщина %.3f мм" % H)
        tab = {}
        for f in (10.7, 11.7, 12.7, 14.0, 14.25, 14.5, 15.0, 15.5):
            r = roots(tm_res, f, L, math.sqrt(emax))
            rte = roots(te_res, f, L, math.sqrt(emax))
            tab[f] = r
            print("  f = %5.2f ГГц: TM n = %s | TE n = %s" % (f, ", ".join("%.4f" % q for q in r) or "-", ", ".join("%.4f" % q for q in rte) or "нет"))
        # n(f) интерполяцией по плотной сетке
        fs = np.linspace(8, 22, 141)
        ns = np.array([max(roots(tm_res, x, L, math.sqrt(emax)) or [1.0]) for x in fs])
        nfun = lambda x, fs=fs, ns=ns: float(np.interp(x, fs, ns))
        for P in (12.3, 11.5):
            d = P * math.sqrt(3) / 2
            print("  шаг %.1f мм (ряды через %.3f мм): частота ослепления TM0 голого стека, ГГц" % (P, d))
            for ph in (90, 30, 0, 60):
                row = "    phi=%2d:" % ph
                for th in (30, 45, 55, 60):
                    b = f_blind(P, th, ph, nfun)
                    row += "  theta=%d: %s" % (th, ("%.2f" % b[0]) if b else "нет")
                print(row)
            # условие на n для 14,5 ГГц и 55°
            n_need = C / (d * 14.5) - math.sin(math.radians(55))
            b55 = f_blind(P, 55, 90, nfun)
            print("    требуется n_пв(14,5) < %.4f; у стека n_пв(14,5) = %.4f; ослепление при 55° на %.2f ГГц, запас над 14,5 ГГц: %+.2f ГГц (%+.1f %%)" % (
                n_need, nfun(14.5), b55[0], b55[0] - 14.5, 100 * (b55[0] - 14.5) / 14.5))
            # угол ослепления на 14,5 и 14,0 ГГц в плоскости вектора обратной решётки
            for f in (14.0, 14.5):
                sv = C / (d * f) - nfun(f)
                print("    угол ослепления на %.1f ГГц в плоскости phi=90: %s" % (f, ("%.1f°" % math.degrees(math.asin(sv))) if abs(sv) <= 1 else "нет"))
    print()
    print("=== предел по частоте в принципе (плоскость вектора обратной решётки, theta = 55°): f_осл = c/(d*(n_пв + sin55))")
    for P in (12.3, 11.5):
        d = P * math.sqrt(3) / 2
        print("  шаг %.1f мм: " % P + "; ".join("n=%.2f: %.2f ГГц (запас %+.2f ГГц, %+.1f %%)" % (
            n, C / (d * (n + math.sin(math.radians(55)))), C / (d * (n + math.sin(math.radians(55)))) - 14.5,
            100 * (C / (d * (n + math.sin(math.radians(55)))) - 14.5) / 14.5) for n in (1.0, 1.03, 1.05, 1.065, 1.08, 1.10, 1.1218, 1.13, 1.15, 1.20, 1.2568)))
    # наблюдаемый резонанс в расчёте 55°/90°: 14,94 ГГц
    for fobs in (14.935, 14.945):
        print("  наблюдаемый резонанс %.3f ГГц при 55°, phi=90 -> n = c/(d f) - sin55 = %.4f" % (fobs, C / (12.3 * math.sqrt(3) / 2 * fobs) - math.sin(math.radians(55))))
