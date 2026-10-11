# -*- coding: utf-8 -*-
"""Сечение горла: волновое сопротивление и поле при 12 кВ для разных вариантов изоляции.
Пластины толщиной t (z = -t/2..t/2), ширина w (x = g/2 .. g/2+w), скругление рёбер rr.
Изолятор: блок |x| <= Wd, |z| <= Td (обволакивает пластины), eps; либо вставка только в зазор (Wd = g/2) высотой Td.
"""
import sys
import numpy as np
sys.path.insert(0, r"C:\WORK\viv12kv")
import es2d as E

U = 12000.0


def case(g, t, w, rr, eps, Wd, Td, h=0.02):
    x = E.graded(max(g / 2 + w + 6, Wd + 4), h, 400.0)
    z = E.graded(max(t / 2 + 6, Td + 4), h, 400.0)

    def cond(X, Z):
        V = np.full(X.shape, np.nan)
        V[E.rounded_rect(X, Z, g / 2, g / 2 + w, -t / 2, t / 2, rr)] = U / 2
        return V

    def epsf(X, Z):
        e = np.ones_like(X)
        e[(X <= Wd) & (Z <= Td)] = eps
        return e
    r = E.line(x, z, cond, epsf, U)
    Ek = r["E"] / 1e3
    air = r["eps"] < 1.01
    # поле на поверхности изолятора со стороны воздуха (ячейки воздуха, соседние с диэлектриком)
    diel = ~air
    nb = np.zeros_like(air)
    nb[:-1, :] |= diel[1:, :]
    nb[1:, :] |= diel[:-1, :]
    nb[:, :-1] |= diel[:, 1:]
    nb[:, 1:] |= diel[:, :-1]
    surf = air & nb
    # отбросить ячейки, касающиеся проводника (тройная точка считается отдельно)
    return r["Z0"], (Ek[air].max() if air.any() else 0), (Ek[diel].max() if diel.any() else 0), \
        (Ek[surf].max() if surf.any() else 0)


print("U = %.0f кВ. Поля в кВ/мм (острые углы зависят от сетки 0,02 мм — сравнивать варианты между собой)" % (U / 1e3))
print("%-46s %6s %8s %8s %8s" % ("вариант", "Z, Ом", "Eвозд", "Eдиэл", "Eповерх"))
rows = [
    ("статья: t3 g2, PLA в зазоре 2x6", dict(g=2, t=3, w=9, rr=0, eps=2.75, Wd=1, Td=3)),
    ("статья, кромки R1,5", dict(g=2, t=3, w=9, rr=1.5, eps=2.75, Wd=1, Td=3)),
    ("t3 g2 блок PE 2,3 40x13", dict(g=2, t=3, w=15, rr=0, eps=2.3, Wd=20, Td=6.5)),
    ("t3 g2 блок PEEK 3,2 40x13", dict(g=2, t=3, w=15, rr=0, eps=3.2, Wd=20, Td=6.5)),
    ("t3 g2 блок СТЭФ 4,4 40x13", dict(g=2, t=3, w=15, rr=0, eps=4.4, Wd=20, Td=6.5)),
    ("t3 g3 блок СТЭФ 4,4 40x13", dict(g=3, t=3, w=15, rr=0, eps=4.4, Wd=20, Td=6.5)),
    ("t3 g3 R1,5 блок СТЭФ 4,4 40x13", dict(g=3, t=3, w=15, rr=1.5, eps=4.4, Wd=20, Td=6.5)),
    ("t3 g4 R1,5 блок СТЭФ 4,4 40x13", dict(g=4, t=3, w=15, rr=1.5, eps=4.4, Wd=20, Td=6.5)),
    ("t6 g4 R3 блок PEEK 3,2 50x20", dict(g=4, t=6, w=15, rr=3, eps=3.2, Wd=25, Td=10)),
    ("t6 g4 R3 блок СТЭФ 4,4 50x20", dict(g=4, t=6, w=15, rr=3, eps=4.4, Wd=25, Td=10)),
    ("t10 g5 R5 блок PE 2,3 60x26", dict(g=5, t=10, w=15, rr=5, eps=2.3, Wd=30, Td=13)),
    ("t10 g5 R5 блок PEEK 3,2 60x26", dict(g=5, t=10, w=15, rr=5, eps=3.2, Wd=30, Td=13)),
]
for nm, kw in rows:
    Z, Ea, Ed, Es = case(**kw)
    print("%-46s %6.1f %8.2f %8.2f %8.2f" % (nm, Z, Ea, Ed, Es), flush=True)
