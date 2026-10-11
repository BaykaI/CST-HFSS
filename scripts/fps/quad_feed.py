# -*- coding: utf-8 -*-
"""Квадрант общей волноводной запитки 1:16 (квадрант 3: x > 0, y > 0; локальные X, Y от центра квадранта).
Дерево по x: E-плоскостные шлейфные ответвители cA (5.25 дБ) -> cB (1.45) / cC (3.34), на Y = -11.5.
Дерево по y: мосты Риблета rbA (5.25) -> rbB (1.45) / rbC (3.34) в каждом из 4 столбцов.
Развязанные плечи - поглощающие нагрузки. Порт 1 - вход (z = -5), порты 2..17 - выходы (z = ZOUT),
номер 2 + 4*rx + ry (rx, ry - ранг от центра решётки: 0 у центра .. 3 край).

  quad_feed.py <метка> [solve=1] [snap=1]"""
import json
import re
import shutil
import sys
from pathlib import Path

import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\fps\kit2\ferrite_ps_kit\scripts")
sys.path.insert(0, r"C:\WORK\fps")
from geom import mat_dielectric
from feedgeom import Geo, load_materials, build_quad2, build_quad3, A, B

W = Path(r"C:\WORK\fps")
tag = sys.argv[1]
OPT = {k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])}
D = 11.505
XC = [-1.5 * D, -0.5 * D, 0.5 * D, 1.5 * D]          # столбцы: ранг 0 (у центра решётки) .. 3
YR = [-1.5 * D, -0.5 * D, 0.5 * D, 1.5 * D]


def best_from_log(log, keys):
    txt = (W / "work" / log).read_text(encoding="utf-8", errors="ignore")
    rows = [l for l in txt.splitlines() if "цель" in l]
    b = min(rows, key=lambda l: float(l.split()[-1]))
    return {k: float(re.search(r"\b%s=(-?[\d.]+)" % k, b).group(1)) for k in keys}


C4 = OPT.get("c4", 0)                                    # c4=1: 4-шлейфные делительные ответвители cA4/cB4/cC4
CP = {n: dict(best_from_log(n + ("4" if C4 else "") + ".log", ["Lb", "w1", "w2", "sp"]), **({"nb": 4} if C4 else {}))
      for n in ("cA", "cB", "cC")}
RB = {}
for n, dflt in (("rbA", dict(Ls=13, wc=18.5, hc=0.5, Lc=4)), ("rbB", dict(Ls=18, wc=18.5, hc=0.5, Lc=4)),
                ("rbC", dict(Ls=15.5, wc=18.5, hc=0.5, Lc=4))):
    try:
        RB[n] = best_from_log(n + ".log", ["Ls", "wc", "hc", "Lc"])
    except Exception:
        RB[n] = dflt

g = Geo("FEED")
V3 = OPT.get("v3", 0)                                  # v3=1: компактный квадрант (выходы E || y)
Q = build_quad3(g, CP) if V3 else build_quad2(g, CP)
ZOUT = Q["ZOUT"]
ZIN = 0.0 if V3 else -5.0

prj_path = W / "work" / (tag + ".cst")
for p in (prj_path, prj_path.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()
de = ci.DesignEnvironment()
import atexit
atexit.register(lambda: de.close() if de.is_connected() else None)
de.set_quiet_mode(True)
prj = de.new_mws()
prj.save(str(prj_path), allow_overwrite=True)
V = lambda c, t=3600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
H = prj.model3d.add_to_history
H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
H("background", 'With Background\n.ResetBackground\n.Type "PEC"\nEnd With')
V('  StoreParameter "eps_w", "2.55"')
H("materials", mat_dielectric("wg", "eps_w", 0.0005) + load_materials())
# геометрия пачками (история длинная)
chunk, size = [], 0
for i, blk in enumerate(g.vba):
    chunk.append(blk)
    size += len(blk)
    if size > 60000 or i == len(g.vba) - 1:
        H("feed %d" % i, "\n".join(chunk))
        chunk, size = [], 0
port = ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "False"\n'
        '.PolarizationAngle "0.0"\n.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "%s"\n'
        '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Xrange "%.4f", "%.4f"\n.Yrange "%.4f", "%.4f"\n'
        '.Zrange "%.4f", "%.4f"\n.Create\nEnd With\n')
xi0, yi0 = (Q["xin"], Q["yin"]) if V3 else (0.0, 0.0)
ptxt = port % (1, "zmin", xi0 - B / 2, xi0 + B / 2, yi0 - A / 2, yi0 + A / 2, ZIN, ZIN)
ox, oy = (A / 2, B / 2) if V3 else (B / 2, A / 2)            # выходы: E || y у компактного
for rx, X in enumerate(XC):
    for ry, Y in enumerate(YR):
        ptxt += port % (2 + 4 * rx + ry, "zmax", X - ox, X + ox, Y - oy, Y + oy, ZOUT, ZOUT)
H("ports", ptxt)
H("boundaries", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
                '.Zmin "electric"\n.Zmax "electric"\nEnd With')
H("freq", 'Solver.FrequencyRange "12.5", "16"')
prj.save()
(W / "work" / (tag + "_params.json")).write_text(json.dumps(dict(CP=CP, RB=RB), ensure_ascii=False, indent=1),
                                                 encoding="utf-8")
print("построено: блоков", len(g.vba), "| ответвители", CP, "| мосты", RB, flush=True)
if OPT.get("snap"):
    V('  SelectTreeItem("Components")\n  Plot.DrawBox False\n  Plot.SetGradientBackground True\n  Plot.WireFrame False')
    for name, view in (("iso", "Perspective"), ("front", "Front"), ("right", "Right"), ("bottom", "Bottom")):
        V('  Plot.RestoreView "%s"\n  Plot.ZoomToStructure\n  Plot.Update\n  Plot.ExportImage "%s", 1600, 1100'
          % (view, str(W / "work" / ("%s_%s.png" % (tag, name)))))
    print("снимки готовы", flush=True)
if OPT.get("solve"):
    V('  ChangeSolverType "HF Time Domain"\n'
      '  With Mesh\n    .MeshType "PBA"\n  End With\n'
      '  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "15"\n    .Set "StepsPerWaveFar", "15"\n'
      '  End With\n'
      '  With Solver\n    .Method "Hexahedral"\n    .StimulationPort "1"\n    .StimulationMode "All"\n'
      '    .SteadyStateLimit "-40"\n    .MeshAdaption "False"\n  End With')
    prj.save()
    V("  Dim ok As Boolean\n  ok = Solver.Start", 36000)
    prj.save()
    de.close()
    m3 = cr.ProjectFile(str(prj_path), allow_interactive=True).get_3d()
    out = {}
    for n in m3.get_tree_items():
        if n.startswith("1D Results\\S-Parameters\\"):
            it = m3.get_result_item(n)
            out.setdefault("f", list(it.get_xdata()))
            out[n.split("\\")[-1]] = [[complex(z).real, complex(z).imag] for z in it.get_ydata()]
    (W / "out" / (tag + ".json")).write_text(json.dumps(out), encoding="utf-8")
    print("решено", flush=True)
de.close()
