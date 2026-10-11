# -*- coding: utf-8 -*-
"""Статическое поле в точках датчиков td_probe (из готового проекта электростатики es/<tag>), пересчёт к U."""
import sys
import json
from pathlib import Path
import numpy as np
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V
import vivfeed as F

es_tag, jfile = sys.argv[1], sys.argv[2]
P = dict(F.FBASE)
P.update(json.loads(Path(jfile).read_text(encoding="utf-8")))
xs = lambda y: float(V.xs_curve(np.array([y]), P)[0])
pts = [("горло_y5", 0.0, 5.0, 0.0), ("горло_y50", 0.0, 50.0, 0.0), ("щель_y150", 0.0, 150.0, 0.0),
       ("щель_y250", 0.0, 250.0, 0.0), ("щель_y330", 0.0, 330.0, 0.0)]
for yv in (240.0, 280.0, 300.0, 330.0, 380.0, 420.0):
    pts.append(("кромка_y%d" % yv, -(xs(yv) - 0.4), yv, 0.0))
pts += [("ES_горячая_точка", -28.0, 301.0, 0.0), ("ES_горячая_точка2", -20.3, 277.0, 1.0)]
d = V.ROOT / "es" / es_tag
pf, of = d / "probe_pts.txt", d / "probe_E.txt"
pf.write_text("\n".join("%.3f %.3f %.3f" % p[1:] for p in pts) + "\n")
de = V.start_de()
import os
if not of.exists():
    prj = de.open_project(str(d / (es_tag + ".cst")))
    prj.schematic.execute_vba_code('Sub Main()\n  SelectTreeItem "2D/3D Results\\E-Field [Es]"\n  With ASCIIExport\n    .Reset\n'
                               '    .FileName "%s"\n    .SetPointFile "%s"\n    .Execute\n  End With\nEnd Sub\n' % (of, pf), timeout=600)
    prj.close()
de.close()
U = json.loads((d / "es_res.json").read_text(encoding="utf-8"))["U"]
rows = []
for l in of.read_text(errors="ignore").splitlines():
    try:
        rows.append([float(q) for q in l.replace(",", ".").split()])
    except ValueError:
        pass
rows = [r for r in rows if len(r) >= 6]
res = []
for (nm, *_), r in zip(pts, rows):
    E = np.sqrt(r[3] ** 2 + r[4] ** 2 + r[5] ** 2) / 1e6 * 12000.0 / U
    res.append((nm, E))
    print("%-20s статика при 12 кВ: %.2f кВ/мм" % (nm, E))
(d / "probe_static12.json").write_text(json.dumps(res, ensure_ascii=False), encoding="utf-8")
