# -*- coding: utf-8 -*-
"""Поле вдоль пути перекрытия по поверхности изолятора (в воздухе, 0,06 мм от поверхности).
1) статья: PLA 2 x 6 мм в зазоре 2 мм между пластинами 3 мм, U = 12,4 кВ (пробой у авторов);
2) наш блок 40 x 13 мм (eps 2,6) вокруг пластин 3 мм, зазор 2 и 3 мм, U = 12 кВ."""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\viv12kv")
import es2d as E


def field_at(r, px, pz):
    i = np.clip(np.searchsorted(r["xc"], px) - 1, 0, len(r["xc"]) - 1)
    j = np.clip(np.searchsorted(r["zc"], pz) - 1, 0, len(r["zc"]) - 1)
    return r["Ex"][i, j], r["Ez"][i, j]


def run(name, g, t, U, ins, path, rr=0.0):
    x = E.graded(30.0, 0.02, 400.0)
    z = E.graded(12.0, 0.02, 400.0)

    def cond(X, Z):
        V = np.full(X.shape, np.nan)
        V[E.rounded_rect(X, Z, g / 2, g / 2 + 15, -t / 2, t / 2, rr)] = U / 2
        return V

    def epsf(X, Z):
        e = np.ones_like(X)
        for (x0, x1, z1, ep) in ins:
            e[(X >= x0) & (X <= x1) & (Z <= z1)] = ep
        return e
    r = E.line(x, z, cond, epsf, U)
    # вдоль пути: касательная составляющая и модуль
    P = np.array(path)
    seg = np.diff(P, axis=0)
    L = np.concatenate([[0], np.cumsum(np.hypot(seg[:, 0], seg[:, 1]))])
    s = np.linspace(0, L[-1], 400)
    px, pz = np.interp(s, L, P[:, 0]), np.interp(s, L, P[:, 1])
    Ex, Ez = field_at(r, px, pz)
    tx, tz = np.gradient(px), np.gradient(pz)
    nrm = np.hypot(tx, tz) + 1e-12
    Et = np.abs(Ex * tx + Ez * tz) / nrm / 1e3
    Em = np.hypot(Ex, Ez) / 1e3
    # напряжение вдоль пути (интеграл касательной составляющей) — для проверки
    print("%-44s Z=%5.1f Ом  путь %.1f мм: Et max %.2f, сред %.2f кВ/мм; |E| max %.2f кВ/мм" %
          (name, r["Z0"], 2 * L[-1], Et.max(), Et.mean(), Em.max()))


d = 0.06
# 1) статья: пластины x 1..16, z +-1,5; PLA x 0..1 (четверть), z до 3. Путь: вдоль стенки PLA над пластиной и по верху PLA
run("статья: PLA 2x6, 12,4 кВ", 2.0, 3.0, 12400.0, [(0.0, 1.0, 3.0, 2.75)],
    [(1.0 + d, 1.5 + d), (1.0 + d, 3.0 + d), (0.0, 3.0 + d)])
run("статья: PLA 2x6, 12,4 кВ, кромки R0,5", 2.0, 3.0, 12400.0, [(0.0, 1.0, 3.0, 2.75)],
    [(1.0 + d, 1.5 + d), (1.0 + d, 3.0 + d), (0.0, 3.0 + d)], rr=0.5)
# 2) блок 40 x 13: |x| <= 20, |z| <= 6,5. Путь по поверхности блока: верх (z = 6,5) от x = 0 до 20, затем бок вниз до z = 0
for g in (2.0, 3.0):
    run("блок 40x13 eps2,6, зазор %g, 12 кВ" % g, g, 3.0, 12000.0, [(0.0, 20.0, 6.5, 2.6)],
        [(0.0, 6.5 + d), (20.0 + d, 6.5 + d), (20.0 + d, 0.0)])
    run("блок 40x13 eps2,6, зазор %g, 20 кВ" % g, g, 3.0, 20000.0, [(0.0, 20.0, 6.5, 2.6)],
        [(0.0, 6.5 + d), (20.0 + d, 6.5 + d), (20.0 + d, 0.0)])
