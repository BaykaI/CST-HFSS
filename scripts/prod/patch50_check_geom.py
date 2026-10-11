# -*- coding: utf-8 -*-
"""Сверка геометрии меди (geom50) с моделью CST: выгрузка STL тел меди из КОПИИ проекта, верхние/нижние грани,
проверка: площадь граней = площади полигонов geom50, центры всех треугольников внутри полигонов (и вне щелей).
  check_geom.py <проект.cst> [prod]   -> runs/geomcheck/report.json"""
import json
import shutil
import struct
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L
import p50extra as X
import geom50

src = Path(sys.argv[1]); prod = len(sys.argv) > 2 and sys.argv[2] == "prod"
W = L.RUNS / ("geomcheck_prod" if prod else "geomcheck")
if W.exists():
    shutil.rmtree(W, ignore_errors=True)
W.mkdir(parents=True)
p = W / "gc.cst"
shutil.copy2(src, p)


def read_stl(fn):
    b = fn.read_bytes()
    if b[:5] == b"solid" and b"facet" in b[:400]:
        tri = []
        cur = []
        for ln in b.decode(errors="replace").splitlines():
            ln = ln.strip()
            if ln.startswith("vertex"):
                cur.append([float(v) for v in ln.split()[1:4]])
                if len(cur) == 3:
                    tri.append(cur); cur = []
        return np.array(tri)
    n = struct.unpack("<I", b[80:84])[0]
    a = np.frombuffer(b[84:84 + n * 50], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    return a["v"].reshape(n, 3, 3).astype(float)


def inside(pt, poly):
    x, y = pt; c = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]; x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            c = not c
    return c


def in_circ(pt, c):
    return (pt[0] - c[0]) ** 2 + (pt[1] - c[1]) ** 2 < (c[2] / 2) ** 2


de = L.start_de()
rep = {}
try:
    prj = de.open_project(str(p))
    names = ["component1:solid2", "component1:solid3", "component1:solid8", "component1:solid9", "component1:solid10"]
    if prod:
        names += ["component1:smapadR", "component1:smapadL"]
    for n in names:
        fn = W / (n.split(":")[1] + ".stl")
        L.vba(prj, 'With STL\n  .Reset\n  .FileName "%s"\n  .Component "%s"\n  .Name "%s"\n  .ScaleToUnit True\n  .Write\nEnd With'
              % (fn, n.split(":")[0], n.split(":")[1]), 300)
    pars = {}
    fnp = W / "pars.txt"
    L.vba(prj, '  Dim h As Integer, i As Long\n  h = FreeFile\n  Open "%s" For Output As #h\n'
               '  For i = 0 To GetNumberOfParameters - 1\n    Print #h, GetParameterName(i) & "=" & CStr(GetParameterNValue(i))\n  Next i\n'
               '  Close #h' % fnp, 300)
    for ln in fnp.read_text(errors="replace").splitlines():
        k, v = ln.split("=", 1)
        pars[k] = float(v.replace(",", "."))
    prj.close()
finally:
    de.close()

P = {k: pars[k] for k in L.P0}
Xp = {k: pars[k] for k in X.EXTRA_PARAMS} if prod else None
G = geom50.build(P, Xp)
# ожидаемые полигоны/круги на каждое тело (модель CST: линия до торца y=-d_Y/2, земля во всю плату - без отступов Gerber)
BX, BY = P["d_X"], P["d_Y"]
exp = {
    "solid2": dict(dark=[G["patch"]], clear=G["slots"], circ_clear=[]),
    "solid3": dict(dark=[[(-BX / 2, -BY / 2), (BX / 2, -BY / 2), (BX / 2, BY / 2), (-BX / 2, BY / 2)]], clear=[],
                   circ_clear=[c for c in G["A"]["bot_clear"]]),
    "solid8": dict(dark=[G["A"]["top"][1][1]], clear=[], circ_clear=[]),
    "solid9": dict(dark=[[(-P["w0"] / 2, -BY / 2), (P["w0"] / 2, -BY / 2), (P["w0"] / 2, -P["L_T"]), (-P["w0"] / 2, -P["L_T"])]], clear=[], circ_clear=[]),
    "solid10": dict(dark=[], clear=[], circ_dark=[(0, 0, P["d_T"])], circ_clear=[]),
}
if prod:
    exp["smapadR"] = dict(dark=[G["A"]["top"][2][1]], clear=[], circ_clear=[])
    exp["smapadL"] = dict(dark=[G["A"]["top"][3][1]], clear=[], circ_clear=[])
for nm, e in exp.items():
    fn = W / (nm + ".stl")
    if not fn.exists():
        rep[nm] = "нет STL"; continue
    T = read_stl(fn)
    if np.abs(T).max() < 1.0:          # STL выгружен в метрах
        T = T * 1000.0
    z = T[:, :, 2]
    ztop = z.max()
    sel = np.all(np.abs(z - ztop) < 1e-6, axis=1)
    tri = T[sel][:, :, :2]
    ar = 0.5 * np.abs((tri[:, 1, 0] - tri[:, 0, 0]) * (tri[:, 2, 1] - tri[:, 0, 1]) - (tri[:, 2, 0] - tri[:, 0, 0]) * (tri[:, 1, 1] - tri[:, 0, 1]))
    cen = tri.mean(axis=1)
    bad = 0
    for c in cen:
        ok = any(inside(c, poly) for poly in e["dark"]) or any(in_circ(c, cc) for cc in e.get("circ_dark", []))
        ok = ok and not any(inside(c, poly) for poly in e["clear"]) and not any(in_circ(c, cc) for cc in e["circ_clear"])
        bad += 0 if ok else 1
    a_exp = sum(abs(geom50.area(pl)) for pl in e["dark"]) - sum(abs(geom50.area(pl)) for pl in e["clear"]) \
        + sum(np.pi * (cc[2] / 2) ** 2 for cc in e.get("circ_dark", [])) - sum(np.pi * (cc[2] / 2) ** 2 for cc in e["circ_clear"])
    rep[nm] = dict(area_cst=float(ar.sum()), area_geom=float(a_exp), triangles=int(len(tri)), centroids_outside=int(bad),
                   bbox=[float(tri[:, :, 0].min()), float(tri[:, :, 0].max()), float(tri[:, :, 1].min()), float(tri[:, :, 1].max())], z=float(ztop))
    print("%-9s S(CST)=%9.4f S(geom)=%9.4f треуг.%4d вне полигонов %d bbox %s" % (nm, ar.sum(), a_exp, len(tri), bad,
                                                                               " ".join("%.3f" % v for v in rep[nm]["bbox"])))
(W / "report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
