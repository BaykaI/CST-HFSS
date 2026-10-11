# -*- coding: utf-8 -*-
"""Ширина луча (-3 дБ, по нулям) и УБЛ по сечениям диаграмм решётки 8x8."""
import math
from pathlib import Path

D = Path(r"C:\WORK\viv\out")
N, d = 8, 12.0


def cut(tag, plane):
    th, g = [], []
    for line in open(D / (tag + "_cut.txt"), encoding="cp1251", errors="replace"):
        if line.startswith("#"):
            continue
        a = line.replace(",", ".").split()
        if abs(float(a[0]) - plane) < 1e-6:
            th.append(float(a[1])); g.append(float(a[2]))
    return th, g


def stats(th, g):
    ip = max(range(len(g)), key=lambda k: g[k])
    pk = g[ip]

    def cross(step):                      # -3 дБ с линейной интерполяцией
        k = ip
        while 0 < k < len(g) - 1 and g[k] > pk - 3:
            k += step
        a, b = k - step, k
        t = (pk - 3 - g[a]) / (g[b] - g[a])
        return th[a] + t * (th[b] - th[a])

    def null(step):                       # первый минимум от максимума
        k = ip
        while 0 < k < len(g) - 1 and not (g[k] <= g[k - 1] and g[k] <= g[k + 1]):
            k += step
        return k

    lo, hi = null(-1), null(+1)
    side = [g[k] for k in range(len(g)) if k < lo or k > hi]
    sll = max(side) - pk if side else float("nan")
    kside = max((k for k in range(len(g)) if k < lo or k > hi), key=lambda k: g[k])
    return dict(peak=pk, th=th[ip], bw3=cross(+1) - cross(-1), bw0=th[hi] - th[lo],
                sll=sll, th_sll=th[kside])


def theory(f, th0):
    lam = 299.792458 / f
    return math.degrees(0.886 * lam / (N * d) / math.cos(math.radians(th0)))


ROWS = [("b00_1425", 0, "0°, E-плоскость", 14.25, 0), ("b00_1425", 90, "0°, H-плоскость", 14.25, 0),
        ("be15_1425", 0, "15°, E-плоскость", 14.25, 15), ("bh15_1425", 90, "15°, H-плоскость", 14.25, 15),
        ("be30_135", 0, "30°, E, 13,5 ГГц", 13.5, 30), ("be30_1425", 0, "30°, E, 14,25 ГГц", 14.25, 30),
        ("be30_15", 0, "30°, E, 15 ГГц", 15.0, 30),
        ("bh30_135", 90, "30°, H, 13,5 ГГц", 13.5, 30), ("bh30_1425", 90, "30°, H, 14,25 ГГц", 14.25, 30),
        ("bh30_15", 90, "30°, H, 15 ГГц", 15.0, 30), ("bd30_1425", 45, "30°, диагональ 45°", 14.25, 30)]
if __name__ == "__main__":
    print("%-22s %7s %6s %8s %8s %8s %9s" % ("луч", "G, дБи", "θmax", "Δθ-3дБ", "теория", "по нулям", "УБЛ, дБ"))
    for tag, pl, name, f, th0 in ROWS:
        s = stats(*cut(tag, pl))
        print("%-22s %7.1f %5.0f° %7.1f° %7.1f° %7.0f° %6.1f (θ=%g°)"
              % (name, s["peak"], s["th"], s["bw3"], theory(f, th0), s["bw0"], s["sll"], s["th_sll"]))
