# -*- coding: utf-8 -*-
"""Проверка вариантов: check_geom, перекрытия, мин. зазор между кольцами, медь у стоек (+-23,5; +-23,5), рисунок."""
import json, sys, itertools, subprocess
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib
V = json.load(open(r"C:\WORK\patch24\meta\panel\pol\variants.json", encoding="utf-8"))
LAB = {"P_S4L21_g5": "P_S4L21_g5: 3x3 шаг 21,5, кольца 12; над срезами (v) кольца 25",
       "P_S4r24_g5": "P_S4r24_g5: 2x2 шаг 34, кольца 24 над срезами (v), 20,9 над целыми углами",
       "P_L45v15_g5": "P_L45v15_g5: 3x3 под 45 град, кольца 15, зазор вдоль v 0,4, вдоль u 4",
       "P_c2r_g8": "P_c2r_g8: 4x4 шаг 15,7, кольца 10,5, срез 2 угла решётки, зазор 8",
       "P_S2L22_g5": "P_S2L22_g5 (план Б): 3x3 шаг 22, кольца 12; над целыми углами (u) кольца 25,5",
       "P_S4L21s27_g5": "P_S4L21s27_g5: как P_S4L21, кольца над срезами 27"}
posts = [(sx * 23.5, sy * 23.5) for sx in (1, -1) for sy in (1, -1)]
def dense(poly, n=80):
    pts = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        for t in np.linspace(0, 1, n, endpoint=False):
            pts.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
    return np.array(pts)
def inside(pt, poly):
    x, y = pt; c = False
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c
def seg_dist(p, a, b):
    p, a, b = map(np.array, (p, a, b)); ab = b - a
    t = np.clip(np.dot(p - a, ab) / np.dot(ab, ab), 0, 1)
    return np.linalg.norm(p - (a + t * ab))
for tag, p in V:
    P = dict(mslib.PL.DEFAULT); P.update(mslib.BASE); P.update(mslib.MS_DEFAULT); P.update(p)
    rings = mslib.ring_polys(P)
    D = [dense(o) for _, o, _, _ in rings]
    gmin = min(np.min(np.linalg.norm(A[:, None, :] - B[None, :, :], axis=2)) for A, B in itertools.combinations(D, 2))
    ovl = any(inside(q, o2) for (_, o1, _, _), (_, o2, _, _) in itertools.permutations(rings, 2) for q in o1)
    ext = max(np.abs(np.array(o)).max() for _, o, _, _ in rings)
    pc = 99.0
    for q in posts:
        for nm, o, i, c in rings:
            on_cu = inside(q, o) and (i is None or not inside(q, i))
            d = 0.0 if on_cu else min(min(seg_dist(q, a, b) for a, b in zip(o, o[1:] + o[:1])),
                                      min(seg_dist(q, a, b) for a, b in zip(i, i[1:] + i[:1])) if i else 99)
            pc = min(pc, d)
    big = sorted(set(round(float(np.ptp(np.array(o)[:, 0])), 2) for _, o, _, _ in rings))
    print("%-12s колец %d | check_geom %s | перекрытие %s | мин. зазор %.2f | крайняя %.1f/%.1f | медь у стойки %.2f %s | размеры по x %s" % (
        tag, len(rings), mslib.check_geom(P) or "ok", "ДА" if ovl else "нет", gmin, ext, P["Sm"] / 2 - 0.3, pc,
        "ok" if pc >= 2.2 else "КОНФЛИКТ", big))
    if len(sys.argv) > 1:
        r = subprocess.run([r"C:\Program Files\CST Studio Suite 2026\Python\python.exe", r"C:\WORK\patch24\meta\ms_view.py", json.dumps(p),
                            r"C:\WORK\patch24\meta\panel\pol\view\%s.png" % tag, LAB.get(tag, tag)], capture_output=True, text=True, encoding="utf-8")
