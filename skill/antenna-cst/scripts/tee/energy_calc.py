# -*- coding: utf-8 -*-
"""Баланс энергии по уже выгруженным S-параметрам (без пересчёта)."""
from pathlib import Path

EXPORT = Path(r"C:\WORK\tee\export")


def read(fn):
    pts = []
    for line in Path(fn).read_text(errors="replace").splitlines():
        t = line.replace(",", ".").split()
        if len(t) >= 2:
            try:
                pts.append((float(t[0]), float(t[1])))
            except ValueError:
                pass
    return pts


curves = {i: read(EXPORT / ("S%d_3.txt" % i)) for i in (1, 2, 3, 4)}
n = min(len(c) for c in curves.values())
worst_f, worst_tot = None, None
for k in range(n):
    f = curves[1][k][0]
    tot = sum(10 ** (curves[i][k][1] / 10.0) for i in (1, 2, 3, 4))
    if worst_tot is None or abs(tot - 1.0) > abs(worst_tot - 1.0):
        worst_f, worst_tot = f, tot

print("возбуждение порта 3 (Н-плечо), %d точек" % n)
print("  худший баланс энергии %.4f на %.2f ГГц (идеал 1,0000)" % (worst_tot, worst_f))
print("  отклонение %.2f %%" % (abs(worst_tot - 1.0) * 100))

# заодно - симметрия деления между боковыми плечами
d = max(abs(curves[1][k][1] - curves[2][k][1]) for k in range(n))
print("  максимальная разница S1,3 и S2,3: %.4f дБ (идеал 0)" % d)
