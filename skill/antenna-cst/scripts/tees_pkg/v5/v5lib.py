# -*- coding: utf-8 -*-
"""Общее для пакета тройника v5: параметры итогового проекта, элементы полости в координатах куба, STL, сечения."""
import json
import struct
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\tees_pkg\v5")
PRJDIR = W / "work" / "tee5_src"


def params():
    P = json.loads((PRJDIR / "Model" / "Parameters.json").read_text(encoding="utf-8"))["parameters"]
    return {p["name"]: float(p["value"]) for p in P}, {p["name"]: p["expr"] for p in P}


P, PEXPR = params()
a, b, cube = P["a"], P["b"], P["cube"]
OX, OY, OZ = cube / 2 - a / 2, cube / 2 - b / 2, cube / 2      # сдвиг модели CST (Lg = 0) в угол куба
y0, y1 = P["y0"], P["y1"]


def C(x=None, y=None, z=None):
    """Координаты модели CST -> координаты куба (начало в углу)."""
    r = []
    if x is not None:
        r.append(x + OX)
    if y is not None:
        r.append(y + OY)
    if z is not None:
        r.append(z + OZ)
    return r[0] if len(r) == 1 else tuple(r)


# полость (вакуум) и металл в полости, координаты куба: (имя, (x0,x1), (y0,y1), (z0,z1))
xV, yV, zV, xV2, zV2, xV3, yV3, zV3 = (P[k] for k in ("xV", "yV", "zV", "xV2", "zV2", "xV3", "yV3", "zV3"))
r1, h1, x1, x2, z2, h2, hs, ls = (P[k] for k in ("r1", "h1", "x1", "x2", "z2", "h2", "hs", "ls"))
CAV = [
    ("боковое плечо у фланца Z = 0 (порт 3)", (C(x=0), C(x=a)), (C(y=0), C(y=b)), (0.0, C(z=-zV / 2))),
    ("боковое плечо у фланца Z = 35 (порт 4)", (C(x=0), C(x=a)), (C(y=0), C(y=b)), (C(z=zV / 2), cube)),
    ("центральная секция", (C(x=0), C(x=xV)), (C(y=y0), C(y=y1)), (C(z=-zV / 2), C(z=zV / 2))),
    ("окно к Н-плечу", (C(x=xV), C(x=xV + xV2)), (C(y=y0), C(y=y1)), (C(z=-zV2 / 2), C(z=zV2 / 2))),
    ("Н-плечо (порт 1)", (C(x=xV + xV2), cube), (C(y=0), C(y=b)), (C(z=-a / 2), C(z=a / 2))),
    ("ступенька Е-плеча", (C(x=a / 2 - xV3 / 2), C(x=a / 2 + xV3 / 2)), (C(y=y1), C(y=y1 + yV3)), (C(z=-zV3 / 2), C(z=zV3 / 2))),
    ("Е-плечо (порт 2)", (C(x=0), C(x=a)), (C(y=y1 + yV3), cube), (C(z=-b / 2), C(z=b / 2))),
]
METAL = [
    ("брусок", (C(x=0), C(x=x2)), (C(y=y0), C(y=h2)), (C(z=-z2 / 2), C(z=z2 / 2))),
    ("ступенька пола Н-плеча", (C(x=xV + xV2), C(x=xV + xV2 + ls)), (C(y=0), C(y=hs)), (C(z=-a / 2), C(z=a / 2))),
]
POST = dict(xc=C(x=x1), zc=C(z=0), r=r1, ybot=C(y=y0), ytop=C(y=h1))   # штырь, ось по Y


def ru(v, nd=3):
    s = ("%." + str(nd) + "f") % v
    return s.replace(".", ",")


def rus(s):
    return s.replace(".", ",")


# ---------------------------------------------------------------------------------------------- STL
def read_stl(fn):
    bts = Path(fn).read_bytes()
    if bts[:5] == b"solid" and b"facet" in bts[:400]:
        v = [list(map(float, l.split()[1:4])) for l in bts.decode(errors="ignore").splitlines() if l.strip().startswith("vertex")]
        t = np.array(v).reshape(-1, 3, 3)
    else:
        n = struct.unpack("<I", bts[80:84])[0]
        arr = np.frombuffer(bts[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
        t = arr["v"].reshape(-1, 3, 3).astype(float)
    return t * 1000 if np.abs(t).max() < 1 else t


def write_stl_mm(tri, path, title):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    with open(path, "wb") as fh:
        fh.write(title.encode("ascii")[:80].ljust(80, b" "))
        fh.write(struct.pack("<I", len(tri)))
        for k in range(len(tri)):
            fh.write(struct.pack("<12fH", *n[k], *tri[k].reshape(-1), 0))


def stl_volume(tri):
    return float(np.sum(np.einsum("ij,ij->i", tri[:, 0], np.cross(tri[:, 1], tri[:, 2]))) / 6.0)


# ---------------------------------------------------------------------------------------------- сечения
def slice_loops(tri, axis, value, a_ax, b_ax, nd=4):
    """Сечение сетки плоскостью coord[axis] = value -> замкнутые контуры в осях (a_ax, b_ax)."""
    d = tri[:, :, axis] - value
    segs = []
    for t, s in zip(tri, d):
        pts = []
        for i, j in ((0, 1), (1, 2), (2, 0)):
            if (s[i] > 0) != (s[j] > 0):
                u = s[i] / (s[i] - s[j])
                p = t[i] + u * (t[j] - t[i])
                pts.append((round(p[a_ax], nd), round(p[b_ax], nd)))
        if len(pts) == 2 and pts[0] != pts[1]:
            segs.append(tuple(pts))
    adj = {}
    for p, q in segs:
        adj.setdefault(p, []).append(q)
        adj.setdefault(q, []).append(p)
    used = set()
    loops = []
    for p, q in segs:
        if (p, q) in used or (q, p) in used:
            continue
        loop = [p]
        prev, cur = p, q
        used.add((p, q))
        while cur != p:
            loop.append(cur)
            nxt = [r for r in adj[cur] if r != prev and (cur, r) not in used and (r, cur) not in used]
            if not nxt:
                break
            used.add((cur, nxt[0]))
            prev, cur = cur, nxt[0]
        loops.append(simplify(loop))
    return loops


def simplify(loop, eps=1e-6):
    """Убрать коллинеарные промежуточные вершины."""
    pts = list(loop)
    changed = True
    while changed and len(pts) > 3:
        changed = False
        out = []
        n = len(pts)
        for i in range(n):
            p0, p1, p2 = np.array(pts[i - 1]), np.array(pts[i]), np.array(pts[(i + 1) % n])
            cr = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p1[1] - p0[1]) * (p2[0] - p0[0])
            if abs(cr) < eps * max(1.0, np.linalg.norm(p2 - p0)):
                changed = True
                continue
            out.append(pts[i])
        pts = out if len(out) >= 3 else pts
    return pts


def area(loop):
    x = np.array([p[0] for p in loop]); y = np.array([p[1] for p in loop])
    return 0.5 * float(np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y))


def inside(pt, loop):
    x, y = pt
    c = False
    n = len(loop)
    for i in range(n):
        x0, y0_ = loop[i]; x1_, y1_ = loop[(i + 1) % n]
        if (y0_ > y) != (y1_ > y):
            xi = x0 + (y - y0_) * (x1_ - x0) / (y1_ - y0_)
            if xi > x:
                c = not c
    return c


def nest_depth(loops):
    """Глубина вложенности каждого контура (0 - внешний)."""
    dep = []
    for i, L in enumerate(loops):
        # точка гарантированно внутри контура L рядом с его ребром не нужна - берём вершину, сдвинутую внутрь
        p = L[0]
        k = 0
        for j, M in enumerate(loops):
            if i != j and abs(area(M)) > abs(area(L)) and inside(p, M):
                k += 1
        dep.append(k)
    return dep
