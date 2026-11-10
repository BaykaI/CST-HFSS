# -*- coding: utf-8 -*-
"""Экспорт плоской геометрии варианта для CAD-картинок деталей (parts/build_parts.py, система Python + CadQuery).
python export_geom.py <tag> -> parts/geom_<tag>.json"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\viv7kv")
import v7lib as L  # noqa: E402

V, F = L.V, L.F
sys.stdout.reconfigure(encoding="utf-8")
tag = sys.argv[1]
P = dict(F.FBASE)
P.update(json.loads((L.ROOT / (tag + ".json")).read_text(encoding="utf-8")))
Q = dict(P)
Q["Lext"] = 0.0
Q["redge"] = 0                                    # контур по вершине кромки (скругление R t/2 - отдельно)
pr = [(round(x, 4), round(y, 4)) for x, y in V.arm_outline(Q)]
yy = np.linspace(0.0, float(P["yh"]), 400)
xs = V.xs_curve(yy, P)
xo, hl, wl, ytop = float(P["xc"]), float(P["hl"]), float(P["wl"]), float(P["yd"]) + float(P.get("wtop", 6.0))
ro = float(P["ro"])
frameR = [(ro, -hl - wl), (xo, -hl - wl), (xo, ytop), (xo - wl, ytop), (xo - wl, -hl), (ro, -hl)]
xf0 = P.get("xf0", max(P["cut_end"] * ro + 0.5, P["xe"] + 1.0))
out = dict(tag=tag, P={k: (float(v) if isinstance(v, (int, float)) else v) for k, v in P.items()},
           armR=pr, ys=[float(v) for v in yy], xs=[float(v) for v in xs], frameR=frameR,
           foot=[float(xf0), float(ro + 2.0), -float(P["yj"]), 0.0],
           tab=[-(float(P["xe"]) + 6.0), -0.5, -float(P["yj"]), 0.0],
           tongue=[list(p) for p in L.tongue_pts(P, 120)] if float(P.get("ytg", 0)) > P["Lb"] else [],
           block=F.block_outline(P))
Q1 = dict(P)
Q1["Lext"] = 0.0
out["armR_rim"] = [(round(x, 4), round(y, 4)) for x, y in V.arm_outline(Q1)]     # кромка по центрам скругления
out["rim"] = [list(map(float, p)) for p in V.rim_polyline(P, 60)]                 # (x, y, r) до yre
Q2 = dict(P)
Q2["yre"] = P["ysl"]
Q2["rb"] = P["t"] / 2 + 0.02
out["kant"] = [list(map(float, p)) for p in V.rim_polyline(Q2, 60)]               # ось канта до ysl
o = Path(__file__).with_name("geom_%s.json" % tag)
o.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print(o, len(pr), len(out["armR_rim"]), out["rim"][-1], out["kant"][-1])
raise SystemExit
o = Path(__file__).with_name("geom_%s.json" % tag)
o.write_text(json.dumps(out, ensure_ascii=False), encoding="utf-8")
print(o, len(pr))
