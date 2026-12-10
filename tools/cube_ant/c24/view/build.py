# -*- coding: utf-8 -*-
"""Тела сцены варианта по runs/<тег>/metrics.json -> STL (мм, z = 0 верх ящика). python build.py тег [cut]"""
import json, sys
import cadquery as cq
from pathlib import Path
tag = sys.argv[1]; CUT = "cut" in sys.argv; CUTY = "cuty" in sys.argv
P = json.load(open(Path(r"C:\WORK\cube_ant\runs") / tag / "metrics.json", encoding="utf-8"))["params"]
OUT = Path(__file__).parent / ("stl_" + tag + ("_cuty" if CUTY else ("_cut" if CUT else ""))); OUT.mkdir(exist_ok=True)
zt = P["g_air"] + P["t_p"]
def box(x1, x2, y1, y2, z1, z2):
    x1, x2 = sorted((x1, x2)); y1, y2 = sorted((y1, y2)); z1, z2 = sorted((z1, z2))
    return cq.Workplane("XY").box(x2 - x1, y2 - y1, z2 - z1, centered=False).translate((x1, y1, z1))
def cyl(x, y, r, z1, z2):
    return cq.Workplane("XY").circle(r).extrude(z2 - z1).translate((x, y, z1))
def poly(pts, z1, z2):
    return cq.Workplane("XY").polyline(pts).close().extrude(z2 - z1).translate((0, 0, z1))
parts = {}
def add(k, s):
    parts[k] = s if k not in parts else parts[k].union(s)
A = P["a_cube"] / 2
add("cube", box(-A, A, -A, A, -P["a_cube"], 0))
add("fr4", box(-P["Lp"] / 2, P["Lp"] / 2, -P["Wp"] / 2, P["Wp"] / 2, P["g_air"], zt))
for s in P["slabs"]:
    z1 = zt + s["h"]; z2 = z1 + s["t"]
    k = "nylon" if s.get("role") else "fr4"
    if "rect" in s:
        r = s["rect"]; add(k, box(r[0], r[1], r[2], r[3], z1, z2))
    elif "circ" in s:
        c = s["circ"]; add(k, cyl(c[0], c[1], c[2], z1, z2))
    else:
        add(k, poly([tuple(p) for p in s["poly"]], z1, z2))
# медь: группы листов с вырезами
TC = 0.1
grp = {}
for s in P["sheets"]:
    g = s["g"]
    if "h" in s: grp.setdefault(g, {"h": s["h"], "add": [], "cut": []})
for s in P["sheets"]:
    g = grp[s["g"]]; z1 = zt + g["h"]
    sh = box(s["rect"][0], s["rect"][1], s["rect"][2], s["rect"][3], z1, z1 + TC) if "rect" in s else cyl(s["circ"][0], s["circ"][1], s["circ"][2], z1, z1 + TC)
    g["cut" if s.get("cut") else "add"].append(sh)
for g in grp.values():
    s = g["add"][0]
    for a in g["add"][1:]: s = s.union(a)
    for c in g["cut"]: s = s.cut(c)
    add("cu", s)
for c in P["cu"]:
    r = c["rect"]; add("cu", box(r[0], r[1], r[2], r[3], zt, zt + TC))
for p in P["pins"]:
    add("pin", cyl(p["x"], p["y"], p["r"], zt + p["h1"], zt + p["h2"]))
add("pin", cyl(P["xf"], P["yf"], P["r_f"], 0, zt + P["hf"]))
gx = {}
for it in P["xb"]:
    if "cyl" in it:
        c = it["cyl"]; s = cyl(c[0], c[1], c[2], c[4], c[5])
    else:
        s = box(*it["brick"])
    g_ = str(it.get("g"))
    k = "col" if g_ == "col" else ("bump" if g_.startswith("bump") else "petg")
    key = (k, it.get("g"))
    if it.get("cut"): gx[key] = gx[key].cut(s)
    else: gx[key] = s if key not in gx else gx[key].union(s)
for (k, g), s in gx.items():
    add(k, s)
if CUTY:  # разрез по оси упоров y = -46: ящик, воротник, PETG и бамперы спереди сняты
    q = box(-400, 400, -400, -46, -400, 200)
    for k in ("cube", "col", "petg", "bump"):
        if k in parts: parts[k] = parts[k].cut(q)
elif CUT:   # вырез четверти (x > 0, y < 0) у ящика, воротника и PETG
    q = box(0, 400, -400, 0, -400, 200)
    for k in ("cube", "col", "petg"):
        if k in parts: parts[k] = parts[k].cut(q)
for k, s in parts.items():
    cq.exporters.export(s, str(OUT / (k + ".stl")), tolerance=0.05, angularTolerance=0.15)
    print(k)
