# -*- coding: utf-8 -*-
"""Дифференциальный фазовращатель 90° (схема Шифмана в волноводе): плечо 1 - волновод a1 длиной L1, плечо 2 -
волновод a2 длиной L2 (eps 2.55). Условия на F0: Δφ = 90° и dΔφ/df = 0. Остаток по 13.5-15 ГГц."""
import numpy as np

C0, EPS, F0 = 299.792458, 2.55, 14.25
beta = lambda f, a: 2 * np.pi * f / C0 * np.sqrt(EPS - (C0 / (2 * a * f)) ** 2)
dbeta = lambda f, a: (beta(f + 1e-4, a) - beta(f - 1e-4, a)) / 2e-4
fq = np.linspace(13.5, 15.0, 61)
print(" a2, мм | L1, мм | L2, мм | Δφ по полосе, ° (мин..макс)")
for a2 in (12.0, 13.0, 14.0, 16.0, 18.0):
    # L2 = L1 * β1'/β2' ; (β1 - β2 L2/L1) L1 = -π/2 (плечо 2 длиннее на 90°)
    r = dbeta(F0, 10.0) / dbeta(F0, a2)
    L1 = (np.pi / 2) / abs(beta(F0, 10.0) - beta(F0, a2) * r)
    L2 = r * L1
    d = np.degrees(beta(fq, a2) * L2 - beta(fq, 10.0) * L1)
    print(" %5.1f  | %6.2f | %6.2f | %6.2f..%6.2f" % (a2, L1, L2, d.min(), d.max()))
