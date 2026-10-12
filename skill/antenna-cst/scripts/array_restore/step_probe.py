# -*- coding: utf-8 -*-
"""Быстрый разбор STEP (AP214, T-FLEX): габариты по CARTESIAN_POINT, цилиндры/конусы/торы/плоскости, тела, имена.
python -I step_probe.py <file.stp> ..."""
import re
import sys
from collections import Counter, defaultdict
sys.stdout.reconfigure(encoding="utf-8")


def parse(fn):
    txt = open(fn, encoding="latin-1").read()
    ents = {}
    for m in re.finditer(r"#(\d+)\s*=\s*([A-Z0-9_]+)\s*\((.*?)\);", txt, re.S):
        ents[int(m.group(1))] = (m.group(2), m.group(3))
    return txt, ents


def nums(s):
    return [float(x) for x in re.findall(r"[-+]?\d*\.?\d+(?:[Ee][-+]?\d+)?", s)]


def main(fn):
    txt, E = parse(fn)
    cnt = Counter(t for t, _ in E.values())
    pts = []
    for t, a in E.values():
        if t == "CARTESIAN_POINT":
            v = nums(a.split(",", 1)[1]) if "," in a else []
            if len(v) >= 3:
                pts.append(v[-3:])
    xs, ys, zs = zip(*pts)
    print("=== %s" % fn)
    print("  тел MANIFOLD_SOLID_BREP: %d, граней ADVANCED_FACE: %d" % (cnt["MANIFOLD_SOLID_BREP"], cnt["ADVANCED_FACE"]))
    print("  габарит X %.2f..%.2f (%.2f)  Y %.2f..%.2f (%.2f)  Z %.2f..%.2f (%.2f)" %
          (min(xs), max(xs), max(xs) - min(xs), min(ys), max(ys), max(ys) - min(ys), min(zs), max(zs), max(zs) - min(zs)))
    surf = Counter()
    rad = defaultdict(list)
    for t, a in E.values():
        if t in ("CYLINDRICAL_SURFACE", "CONICAL_SURFACE", "TOROIDAL_SURFACE", "SPHERICAL_SURFACE", "PLANE",
                 "B_SPLINE_SURFACE_WITH_KNOTS", "SURFACE_OF_REVOLUTION", "SURFACE_OF_LINEAR_EXTRUSION"):
            surf[t] += 1
            v = nums(a.split(",", 1)[1]) if "," in a else []
            if t == "CYLINDRICAL_SURFACE" and v:
                rad["цил R"].append(round(v[-1], 3))
            if t == "CONICAL_SURFACE" and len(v) >= 2:
                rad["конус R,угол"].append((round(v[-2], 3), round(v[-1], 4)))
            if t == "TOROIDAL_SURFACE" and len(v) >= 2:
                rad["тор R,r"].append((round(v[-2], 3), round(v[-1], 3)))
            if t == "SPHERICAL_SURFACE" and v:
                rad["сфера R"].append(round(v[-1], 3))
        if t == "CIRCLE":
            v = nums(a.split(",", 1)[1]) if "," in a else []
            if v:
                rad["окружности R"].append(round(v[-1], 3))
    print("  поверхности:", dict(surf))
    for k, v in rad.items():
        c = Counter(v)
        print("  %s: %s" % (k, ", ".join("%s×%d" % (x, n) for x, n in sorted(c.items(), key=lambda z: str(z[0])))[:600]))
    # z-уровни плоскостей (по точкам осей плоскостей)
    zl = Counter()
    for t, a in E.values():
        if t == "PLANE":
            ref = re.findall(r"#(\d+)", a)
            if ref:
                ax = E.get(int(ref[0]))
                if ax and ax[0] == "AXIS2_PLACEMENT_3D":
                    r2 = re.findall(r"#(\d+)", ax[1])
                    p = E.get(int(r2[0]))
                    d = E.get(int(r2[1])) if len(r2) > 1 else None
                    if p and d:
                        pv = nums(p[1].split(",", 1)[1])[-3:]
                        dv = nums(d[1].split(",", 1)[1])[-3:]
                        zl["n=(%.0f,%.0f,%.0f) @ (%.2f,%.2f,%.2f)" % (*dv, *pv)] += 1
    print("  плоскости (нормаль @ точка):")
    for k, n in sorted(zl.items())[:40]:
        print("    ", k, "×%d" % n if n > 1 else "")
    names = re.findall(r"PRODUCT\('([^']*)'", txt)
    print("  PRODUCT:", names[:10])
    units = re.findall(r"SI_UNIT\([^)]*\)", txt)
    print("  единицы:", units[:3])


if __name__ == "__main__":
    for f in sys.argv[1:]:
        main(f)
