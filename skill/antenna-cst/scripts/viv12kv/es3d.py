# -*- coding: utf-8 -*-
"""3D электростатика узла ввода (CST EM Studio, E-Static): геометрия как в vivfeed (без портов/мониторов),
левая лапа + жила = U, правая лапа + оплётка = 0. Поле выгружается в наборах точек (ASCIIExport по файлу точек):
 S1 — поверхность блока со стороны воздуха (0,3 мм), S2 — объём изолятора у узла ввода, S3 — воздух у выхода лап из блока.
python es3d.py <tag> <json параметров> [U, В]"""
import json
import sys
import time
from pathlib import Path
import numpy as np
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V
import vivfeed as F

tag = sys.argv[1]
P = dict(F.FBASE)
P.update(json.loads(Path(sys.argv[2]).read_text(encoding="utf-8")))
P["nfer"] = 0
U = float(sys.argv[3]) if len(sys.argv) > 3 else 24000.0
d = V.ROOT / "es" / tag
d.mkdir(parents=True, exist_ok=True)
SKIP = ("port", "ff ", "probe", "mesh", "solver", "boundaries", "background", "frequency")

de = V.start_de()
prj = de.new_ems()
prj.save(str(d / (tag + ".cst")), allow_overwrite=True)
Vb = lambda c, t=600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)


class Proxy:
    """Пропускает в историю только геометрию и материалы."""
    def __init__(self, p):
        self.p = p
        self.model3d = self
        self.schematic = p.schematic

    def add_to_history(self, name, code):
        if name.startswith(SKIP):
            return
        return self.p.model3d.add_to_history(name, code)


H = prj.model3d.add_to_history
H("solver type", 'ChangeSolverType "LF EStatic"')
F.build_feed(Proxy(prj), P)
H("background", 'With Background\n.ResetBackground\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n'
  '.XminSpace "100"\n.XmaxSpace "100"\n.YminSpace "100"\n.YmaxSpace "100"\n.ZminSpace "100"\n.ZmaxSpace "100"\n'
  '.ApplyInAllDirections "False"\nEnd With')
H("boundaries", 'With Boundary\n.Xmin "open"\n.Xmax "open"\n.Ymin "open"\n.Ymax "open"\n.Zmin "open"\n.Zmax "open"\n'
  '.Xsymmetry "none"\n.Ysymmetry "none"\n.Zsymmetry "none"\n.ApplyInAllDirections "False"\nEnd With')
def face_id(sol):
    """Первый существующий номер грани тела: пробуем создать и сразу удалить потенциал."""
    fn = d / "fid.txt"
    Vb('  Dim i As Long, h As Integer\n  h = FreeFile\n  Open "%s" For Output As #h\n  For i = 0 To 400\n'
       '    On Error Resume Next\n    Err.Clear\n    With Potential\n      .Reset\n      .Name "tst"\n      .Value "0"\n'
       '      .Type "Fixed"\n      .AddFace "%s", CStr(i)\n      .Create\n    End With\n'
       '    If Err.Number = 0 Then\n      Print #h, i\n      Potential.Delete "tst"\n      Exit For\n    End If\n  Next i\n'
       '  Close #h' % (fn, sol))
    return int(fn.read_text().strip())


for nm, sol, val in (("hv", "ant:armL", U), ("gnd", "ant:armR", 0.0)):
    fid = face_id(sol)
    print("грань %s: %d" % (sol, fid), flush=True)
    H("potential " + nm, 'With Potential\n.Reset\n.Name "%s"\n.Value "%g"\n.Type "Fixed"\n.AddFace "%s", "%d"\n.Create\nEnd With'
      % (nm, val, sol, fid))
Vb('  With EStaticSolver\n    .Reset\n    .Method "Tetrahedral Mesh"\n    .Accuracy "1e-6"\n    .TetSolverOrder "2"\n'
   '    .TetAdaption "True"\n    .TetAdaptionMinCycles "8"\n    .TetAdaptionMaxCycles "14"\n    .TetAdaptionAccuracy "0.001"\n    .TetAdaptionRefinementPercentage "20"\n'
   '    .OpenBCChargeFree "True"\n    .UseMaxNumberOfThreads "True"\n  End With')
prj.save()
t0 = time.time()
Vb("  EStaticSolver.Start", 14400)
prj.save()
print("решено за %.1f мин" % ((time.time() - t0) / 60), flush=True)

Wb, Tb, Lbk, Lb = P["Wb"], P["Tb"], P["Lbk"], P["Lb"]
g = 0.3
sets = {}
poly = np.array(F.block_outline(P))
from matplotlib.path import Path as MPath
zs = np.arange(0, Tb + 1e-9, 0.5)
Wmax = np.abs(poly[:, 0]).max()
gx, gy = np.meshgrid(np.arange(-Wmax, Wmax + 1e-9, 0.5), np.arange(-Lbk, Lb + 1e-9, 1.0))
inside = MPath(poly).contains_points(np.c_[gx.ravel(), gy.ravel()], radius=-0.01)
pts = [(x, y, Tb + g) for x, y in zip(gx.ravel()[inside], gy.ravel()[inside])]
for (x1, y1), (x2, y2) in zip(poly[:-1], poly[1:]):          # боковые грани: наружу на g
    L = np.hypot(x2 - x1, y2 - y1)
    nx, ny = (y2 - y1) / L, -(x2 - x1) / L                    # контур против часовой -> правая нормаль наружу
    for s in np.arange(0, L + 1e-9, 1.0):
        px, py = x1 + (x2 - x1) * s / L + g * nx, y1 + (y2 - y1) * s / L + g * ny
        pts += [(px, py, z) for z in zs]
sets["S1_поверхность_блока"] = pts
sets["S2_изолятор_у_ввода"] = [(x, y, z) for x in np.arange(-12, 12.01, 0.5) for y in np.arange(-100, 40.01, 1.0)
                                for z in np.arange(0, Tb - 0.25, 0.5)]
gx, gy = np.meshgrid(np.arange(-Wmax - 25, Wmax + 25.01, 0.5), np.arange(-10, Lb + 25.01, 1.0))
outside = ~MPath(poly).contains_points(np.c_[gx.ravel(), gy.ravel()], radius=g)
sets["S3_воздух_у_выхода_лап"] = [(x, y, z) for x, y in zip(gx.ravel()[outside], gy.ravel()[outside])
                                   for z in np.arange(0, 4.01, 0.5)]
res = {}
for nm, pp in sets.items():
    pf = d / (nm + "_pts.txt")
    pf.write_text("\n".join("%.3f %.3f %.3f" % p for p in pp) + "\n")
    of = d / (nm + "_E.txt")
    if of.exists():
        of.unlink()
    Vb('  SelectTreeItem "2D/3D Results\\E-Field [Es]"\n  With ASCIIExport\n    .Reset\n    .FileName "%s"\n'
       '    .SetPointFile "%s"\n    .Execute\n  End With' % (of, pf), 7200)
    rows = []
    for line in of.read_text(errors="ignore").splitlines():
        v = line.replace(",", ".").split()
        try:
            rows.append([float(q) for q in v])
        except ValueError:
            continue
    a = np.array(rows)
    E = np.sqrt(np.sum(a[:, 3:6] ** 2, axis=1)) / 1e6        # В/м -> кВ/мм
    i = int(np.argmax(E))
    res[nm] = dict(Emax_kV_mm=float(E[i]), at=[float(q) for q in a[i, :3]], p99=float(np.percentile(E, 99.9)), n=len(E))
    np.save(d / (nm + ".npy"), np.c_[a[:, :3], E])
    print("%-26s Emax %.2f кВ/мм в (%.1f, %.1f, %.1f); 99,9%% точек ниже %.2f; точек %d" %
          (nm, E[i], a[i, 0], a[i, 1], a[i, 2], res[nm]["p99"], len(E)), flush=True)
(d / "es_res.json").write_text(json.dumps(dict(U=U, res=res), ensure_ascii=False, indent=1), encoding="utf-8")
prj.close()
de.close()
