"""Растровая DRC узла питания (±R мм вокруг центра, шаг 0,01 мм): щели в меди и перемычки меди уже d мм
(морфологическое открытие диском d/2). python3.12 gaps_raster.py <params.json> [d=0.2] [R=12]"""
import sys, json, math
import numpy as np
from matplotlib.path import Path
from scipy import ndimage
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from gaps import layers

fn = sys.argv[1]
d = float(sys.argv[2]) if len(sys.argv) > 2 else 0.2
P = json.load(open(fn))
R = float(sys.argv[3]) if len(sys.argv) > 3 else P["rr"] + P["wr"] + 4
h = 0.01
xs = np.arange(-R, R, h)
X, Y = np.meshgrid(xs, xs)
pts = np.c_[X.ravel(), Y.ravel()]
disk_r = int(round(d / 2 / h))
yy, xx = np.ogrid[-disk_r:disk_r + 1, -disk_r:disk_r + 1]
disk = xx * xx + yy * yy <= disk_r * disk_r
hole = np.hypot(X, Y) <= 0.3        # отверстие под жилу Ø0,6
for lname, L in zip(("верх", "низ"), layers(P)):
    cu = np.zeros(X.shape, bool)
    for name, poly in L.items():
        if name == "площадка оплётки":
            m = (np.hypot(X, Y) <= P["rpad"]) & (np.hypot(X, Y) >= P["rd"])
        else:
            m = Path(poly).contains_points(pts).reshape(X.shape)
        cu |= m
    if lname == "низ":
        cu &= np.hypot(X, Y) >= P["rd"]      # антипад
    else:
        cu &= ~hole
    empty = ~cu & ~hole
    narrow_gap = empty & ~ndimage.binary_opening(empty, structure=disk)
    narrow_cu = cu & ~ndimage.binary_opening(cu, structure=disk)
    # убираем краевые эффекты окна
    edge = (np.abs(X) > R - 2 * d) | (np.abs(Y) > R - 2 * d)
    narrow_gap &= ~edge; narrow_cu &= ~edge
    for kind, m in (("щели уже %.2f мм" % d, narrow_gap), ("перемычки меди уже %.2f мм" % d, narrow_cu)):
        lab, n = ndimage.label(m)
        if n == 0:
            print(f"  {lname}: {kind} — нет")
            continue
        sizes = ndimage.sum(m, lab, range(1, n + 1)) * h * h
        big = [(i + 1, s) for i, s in enumerate(sizes) if s > 2 * h * h]
        cms = ndimage.center_of_mass(m, lab, [i for i, _ in big])
        locs = ", ".join(f"({xs[int(c[1])]:.2f}; {xs[int(c[0])]:.2f}) {s:.4f} мм²" for (i, s), c in zip(big, cms))
        print(f"  {lname}: {kind} — {len(big)} шт.: {locs}")
