# -*- coding: utf-8 -*-
"""Раскладки и спецификации вариантов. python layouts.py <набор>  -> specs\\*.json"""
import json
import sys

import numpy as np

EL0 = {"guide": [[2.9, -34.1, -16.5], [3.6, -16.5, 0]],
       "diel": [["cyl", 1.41, 0, -16.5, -14.08], ["cyl", 3.6, 0, -14.08, 0.4], ["cone", 3.6, 0.5, 0.4, 28.4]], "wall": 0.25}


def plus(d, amps=(0.943, 0.726, 0.347)):
    a0, a1, a2 = amps
    L = []
    for y in (d / 2, -d / 2):
        for x, a in ((5 * d / 2, a2), (3 * d / 2, a1), (d / 2, a0), (-d / 2, a0), (-3 * d / 2, a1), (-5 * d / 2, a2)):
            L.append([x, y, a])
    for x in (d / 2, -d / 2):
        for y, a in ((5 * d / 2, a2), (3 * d / 2, a1), (-3 * d / 2, a1), (-5 * d / 2, a2)):
            L.append([x, y, a])
    return L


def grid(n, d, ped=0.4, cut_corners=0, circ=None):
    """n×n, шаг d; спад: (ped + (1-ped)·cos²(πr/2R)) по радиусу r (R - до края раскрыва + полшага);
    cut_corners - срезать k элементов в каждом углу (треугольником); circ - оставить r <= circ·d."""
    c = (n - 1) / 2
    pts = []
    for i in range(n):
        for j in range(n):
            x, y = (i - c) * d, (j - c) * d
            ii, jj = min(i, n - 1 - i), min(j, n - 1 - j)
            if cut_corners and ii + jj < cut_corners:
                continue
            if circ and np.hypot(x, y) > circ * d + 1e-9:
                continue
            pts.append([x, y])
    R = max(np.hypot(x, y) for x, y in pts) + d / 2
    return [[round(x, 4), round(y, 4), round(ped + (1 - ped) * np.cos(np.pi * np.hypot(x, y) / (2 * R)) ** 2, 4)] for x, y in pts]


def spec(name, layout, elem=EL0, metal="plate", mesh=12, **kw):
    s = {"name": name, "layout": layout, "elem": elem, "metal": metal, "mesh": mesh, "sym": True, "tand": 0.0055, "plate_margin": 1.0}
    s.update(kw)
    json.dump(s, open("specs/%s.json" % name, "w"), indent=1)
    return name


if __name__ == "__main__":
    which = sys.argv[1]
    mesh = int(sys.argv[2]) if len(sys.argv) > 2 else 12
    out = []
    if which == "pitch":
        for d in (7.8, 8.5, 9.0, 10.0):
            out.append(spec("p20_d%s" % str(d).replace(".", "p"), plus(d), mesh=mesh))
    elif which == "layouts":
        d = float(sys.argv[3]) if len(sys.argv) > 3 else 8.0
        tag = str(d).replace(".", "p")
        out.append(spec("g16_d%s" % tag, grid(4, d), mesh=mesh))
        out.append(spec("g21_d%s" % tag, grid(5, d, cut_corners=1), mesh=mesh))
        out.append(spec("g25_d%s" % tag, grid(5, d), mesh=mesh))
        out.append(spec("g32_d%s" % tag, grid(6, d, cut_corners=1), mesh=mesh))
    print(" ".join(out))


def steer(layout, th0, ph0, f0=34.0, sign=-1.0):
    """Фазы для отклонения луча в (θ0, φ0): φn = sign·k·(x·u0 + y·v0), град; k на f0."""
    k = 2 * np.pi * f0 / 299.792458
    u0, v0 = np.sin(np.radians(th0)) * np.cos(np.radians(ph0)), np.sin(np.radians(th0)) * np.sin(np.radians(ph0))
    out = []
    for p in layout:
        ph = np.degrees(sign * k * (p[0] * u0 + p[1] * v0))
        out.append([p[0], p[1], p[2], round(float((ph + 180) % 360 - 180), 3)])
    return out


SCANS = {"E20": (20.0, 90.0, "x"), "H20": (20.0, 0.0, "y"), "D20": (float(np.degrees(np.arcsin(np.sqrt(2) * np.sin(np.radians(20))))), 45.0, "none")}


def scan_specs(base_name, cases=("E20", "H20", "D20"), sign=-1.0, mesh=12):
    s = json.load(open("specs/%s.json" % base_name, encoding="utf-8"))
    names = []
    for c in cases:
        th0, ph0, sym = SCANS[c]
        t = dict(s)
        t["name"] = "%s_%s" % (base_name, c)
        t["layout"] = steer(s["layout"], th0, ph0, sign=sign)
        t["sym"] = sym
        t["mesh"] = mesh
        t["scan"] = [th0, ph0]
        json.dump(t, open("specs/%s.json" % t["name"], "w"), indent=1)
        names.append(t["name"])
    return names
