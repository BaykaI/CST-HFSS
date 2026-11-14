# -*- coding: utf-8 -*-
"""Параметрическая модель решётки диэлектрических стержней в круглых волноводах (Ka, 32–35 ГГц) для CST 2024.
  python gen.py <spec.json>      (Python 3.9)  -> work\\<name>.cst, work\\<name>_out\\summary.json + ff_*.txt
spec: name, layout [[x, y, amp], ...], elem {...}, metal: "tubes_open" | "tubes_closed" | "plate", mesh (ячеек на λ),
      sym (bool), tand, eps, fr [..], plate_margin
elem: guide [[R, z1, z2], ...] - внутренние радиусы участков волновода снизу вверх (z1 < z2 <= 0, z = 0 - срез),
      diel [[kind, r1, r2, z1, z2], ...] - kind "cyl" (r1) / "cone" (r1 -> r2), wall - толщина стенок трубок.
Порты: H11 (TE11) в нижнем участке, E || y принудительно (AdjustPolarization), ориентация zmin."""
import json
import os
import re
import shutil
import sys
import time

sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2026\AMD64\python_cst_libraries")
import cst.interface as ci  # noqa: E402
import cst.results as cr  # noqa: E402

BASE = r"C:\WORK\reshetca7"
W = os.path.join(BASE, "work")
sp = json.load(open(sys.argv[1], encoding="utf-8"))
NAME = sp["name"]
P = os.path.join(W, NAME + ".cst")
OUT = os.path.join(W, NAME + "_out")
for p in (P, P[:-4], OUT):
    if os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True)
    elif os.path.exists(p):
        os.unlink(p)
os.makedirs(OUT)
E_ = sp["elem"]
G, DI, WALL = E_["guide"], E_["diel"], E_.get("wall", 0.25)
LAY = sp["layout"]
MESH = sp.get("mesh", 8)
FR = sp.get("fr", [32, 33, 33.5, 34, 35])
zF = G[0][1]


def cyl(name, comp, mat, ro, ri, z1, z2, x, y):
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.OuterRadius "%g"\n.InnerRadius "%g"\n.Axis "z"\n'
            '.Zrange "%g", "%g"\n.Xcenter "%g"\n.Ycenter "%g"\n.Segments "0"\n.Create\nEnd With\n') % (name, comp, mat, ro, ri, z1, z2, x, y)


def cone(name, comp, mat, r1, r2, z1, z2, x, y):
    return ('With Cone\n.Reset\n.Name "%s"\n.Component "%s"\n.Material "%s"\n.BottomRadius "%g"\n.TopRadius "%g"\n.Axis "z"\n'
            '.Zrange "%g", "%g"\n.Xcenter "%g"\n.Ycenter "%g"\n.Segments "0"\n.Create\nEnd With\n') % (name, comp, mat, r1, r2, z1, z2, x, y)


_sym = sp.get("sym", True)
_sym = "xy" if _sym is True else ("none" if _sym is False else _sym)
SYMXY = ("magnetic" if "x" in _sym else "none", "electric" if "y" in _sym else "none")
H = []
H.append(("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With\nSolver.FrequencyRange "%g", "%g"' % (
    sp.get("f1", 32), sp.get("f2", 35))))
H.append(("background", 'With Background\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\n.XminSpace "0.0"\n.XmaxSpace "0.0"\n.YminSpace "0.0"\n'
          '.YmaxSpace "0.0"\n.ZminSpace "0.0"\n.ZmaxSpace "0.0"\nEnd With\n'
          'With Boundary\n.Xmin "expanded open"\n.Xmax "expanded open"\n.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "expanded open"\n'
          '.Zmax "expanded open"\n.Xsymmetry "%s"\n.Ysymmetry "%s"\n.Zsymmetry "none"\nEnd With' % (
              SYMXY)))
H.append(("material", 'With Material\n.Reset\n.Name "ABS"\n.FrqType "all"\n.Type "Normal"\n.Epsilon "%g"\n.Mu "1"\n.TanD "%g"\n.TanDFreq "34"\n'
          '.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.97", "0.77", "0.44"\n.Create\nEnd With' % (sp.get("eps", 2.4), sp.get("tand", 0.0055))))
# ---- стержни
s = ""
for i, (x, y, a, *_) in enumerate(LAY, 1):
    names = []
    DIi = sp["elems"][sp["etype"][i - 1]]["diel"] if "etype" in sp else DI      # гибрид: свой излучатель у каждого элемента
    for k, (kind, r1, r2, z1, z2) in enumerate(DIi):
        nm = "r%d_%d" % (i, k)
        s += (cyl(nm, "rods", "ABS", r1, 0, z1, z2, x, y) if kind == "cyl" else cone(nm, "rods", "ABS", r1, r2, z1, z2, x, y))
        names.append(nm)
    s += "".join('Solid.Add "rods:%s", "rods:%s"\n' % (names[0], n) for n in names[1:])
H.append(("rods", s))
# ---- металл
s = ""
mode = sp.get("metal", "tubes_closed")
if mode.startswith("tubes"):
    for i, (x, y, a, *_) in enumerate(LAY, 1):
        names = []
        for k, (R, z1, z2) in enumerate(G):
            nm = "t%d_%d" % (i, k)
            s += cyl(nm, "metal", "PEC", R + WALL, R, z1, z2, x, y)
            names.append(nm)
            if mode == "tubes_closed" and k > 0 and abs(G[k - 1][0] - R) > 1e-9:          # кольцо, закрывающее ступеньку
                rin, rout = min(R, G[k - 1][0]), max(R, G[k - 1][0]) + WALL
                nm2 = "c%d_%d" % (i, k)
                if R > G[k - 1][0]:
                    s += cyl(nm2, "metal", "PEC", rout, rin, z1 - WALL, z1, x, y)
                else:
                    s += cyl(nm2, "metal", "PEC", rout, rin, z1, z1 + WALL, x, y)
                names.append(nm2)
        s += "".join('Solid.Add "metal:%s", "metal:%s"\n' % (names[0], n) for n in names[1:])
elif mode == "plate_tubes":                                                               # пластина + трубки под ней
    tP = sp.get("plate_t", 2.0)
    if "plate_size" in sp:
        sx, sy = sp["plate_size"]
        x0, x1, y0, y1 = -sx / 2, sx / 2, -sy / 2, sy / 2
    else:
        m = sp.get("plate_margin", 3.0)
        xs, ys = [p[0] for p in LAY], [p[1] for p in LAY]
        rT = G[-1][0] + WALL
        x0, x1, y0, y1 = min(xs) - rT - m, max(xs) + rT + m, min(ys) - rT - m, max(ys) + rT + m
    s += ('With Brick\n.Reset\n.Name "plate"\n.Component "metal"\n.Material "PEC"\n.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n'
          '.Zrange "%g", "0"\n.Create\nEnd With\n') % (x0, x1, y0, y1, -tP)
    for i, (x, y, a, *_) in enumerate(LAY, 1):
        R = G[-1][0]
        s += cyl("h%d" % i, "metal", "PEC", R, 0, -tP, 0, x, y) + 'Solid.Subtract "metal:plate", "metal:h%d"\n' % i
        s += cyl("t%d" % i, "metal", "PEC", R + WALL, R, zF, -tP, x, y) + 'Solid.Add "metal:plate", "metal:t%d"\n' % i
else:                                                                                     # плита с отверстиями
    m = sp.get("plate_margin", 1.0)
    rmax = max(R for R, _, _ in G)
    xs, ys = [p[0] for p in LAY], [p[1] for p in LAY]
    s += ('With Brick\n.Reset\n.Name "plate"\n.Component "metal"\n.Material "PEC"\n.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "%g", "0"\n'
          '.Create\nEnd With\n') % (min(xs) - rmax - m, max(xs) + rmax + m, min(ys) - rmax - m, max(ys) + rmax + m, zF)
    for i, (x, y, a, *_) in enumerate(LAY, 1):
        for k, (R, z1, z2) in enumerate(G):
            s += cyl("h%d_%d" % (i, k), "metal", "PEC", R, 0, z1, z2, x, y) + 'Solid.Subtract "metal:plate", "metal:h%d_%d"\n' % (i, k)
if sp.get("ellip"):                                                                         # эллиптический участок у порта
    Le, Rye = sp["ellip"]
    R0e = G[0][0]
    for i, (x, y, a, *_) in enumerate(LAY, 1):
        s += cyl("el%d" % i, "metal", "PEC", R0e, 0, zF, zF + Le, x, y)
        s += ('With ECylinder\n.Reset\n.Name "ei%d"\n.Component "metal"\n.Material "PEC"\n.Xradius "%g"\n.Yradius "%g"\n.Axis "z"\n'
              '.Zrange "%g", "%g"\n.Xcenter "%g"\n.Ycenter "%g"\n.Segments "0"\n.Create\nEnd With\n') % (i, R0e, Rye, zF, zF + Le, x, y)
        s += 'Solid.Subtract "metal:el%d", "metal:ei%d"\n' % (i, i)
H.append(("metal", s))
# ---- порты
R0 = G[0][0]
s = ""
PL = [p for p in LAY if (p[0] > -1e-6 or "x" not in _sym) and (p[1] > -1e-6 or "y" not in _sym)]   # порты по ту сторону плоскостей симметрии не задаются
STG, ROWP = sp.get("stagger", 0.0), sp.get("rowpitch", 1.0)
def zport(y):                                                                        # нечётные ряды — порт выше на STG
    return zF + (STG if STG and int(round(y / ROWP)) % 2 else 0.0)
if STG:
    s2 = ""
    for i, (x, y, a, *_) in enumerate(LAY, 1):
        if zport(y) > zF:
            s2 += cyl("pf%d" % i, "metal", "PEC", R0, 0, zF, zport(y), x, y) + 'Solid.Add "metal:plate", "metal:pf%d"\n' % i
    H.append(("stagger", s2))
import math
def phport(y, ph):                                                                   # порт выше на d: фаза меньше на β·d (β TE11 на 34 ГГц)
    if zport(y) == zF:
        return ph
    b = math.sqrt((2 * math.pi * 34 / 299.792458) ** 2 - (1.8412 / R0) ** 2)
    return ph - math.degrees(b * (zport(y) - zF))
for i, (x, y, a, *_) in enumerate(PL, 1):
    s += ('With Port\n.Reset\n.PortNumber "%d"\n.NumberOfModes "1"\n.AdjustPolarization "%s"\n.PolarizationAngle "90.0"\n'
          '.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "False"\n'
          '.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With\n') % (
        i, "False" if sp.get("ellip") else "True", x - R0, x + R0, y - R0, y + R0, zport(y), zport(y))   # с эллипсом мода однозначна
H.append(("ports", s))
H.append(("solver", 'Mesh.SetCreator "High Frequency"\nWith Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n'
          '.SteadyStateLimit "-40"\n.MeshAdaption "False"\n.AutoNormImpedance "False"\n.NormingImpedance "50"\n'
          '.CalculateModesOnly "False"\n.SParaSymmetry "False"\n.StoreTDResultsInCache "False"\nEnd With'))
# CST 2026: одновременное возбуждение - через CombineResults.AddToExcitationList + ActivateExcitation "Simultaneous"
# (старые .SimultaneousExcitation/.ExcitationPortMode молча игнорируются - порты считаются по одному)
s = ('With CombineResults\n.Reset\n.SetMonitorType "frequency"\n.SetOffsetType "phase"\n.SetReferenceFrequency "%g"\n'
     '.EnableAutomaticLabeling "False"\n.SetLabel "arr"\n.SetNone\n' % sp.get("fref", 34))
s += "".join('.SetExcitationValues "port", "%d", 1, "%g", "%g"\n' % (i, p[2], phport(p[1], p[3] if len(p) > 3 else 0.0)) for i, p in enumerate(PL, 1))
s += '.AddToExcitationList\nEnd With\n'
s += ('With Solver\n.ResetExcitationModes\n.SParameterPortExcitation "False"\n.StimulationPort "Selected"\n'
      '.SetSimultaneousExcitationOffset "Phaseshift"\n.PhaseRefFrequency "%g"\n.ActivateExcitation "Simultaneous", "arr", "1", "True"\nEnd With'
      % sp.get("fref", 34))
H.append(("excitation", s))
H.append(("mesh", 'With Mesh\n.MeshType "PBA"\n.SetCreator "High Frequency"\nEnd With\nWith MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%%\n'
          '.Set "StepsPerWaveNear", "%d"\n.Set "StepsPerWaveFar", "%d"\n.Set "WavelengthRefinementSameAsNear", "1"\n.Set "StepsPerBoxNear", "15"\n'
          '.Set "StepsPerBoxFar", "1"\n.Set "UseRatioLimitGeometry", "1"\n.Set "RatioLimitGeometry", "20"\nEnd With' % (MESH, MESH)))
H.append(("monitors", "\n".join('With Monitor\n.Reset\n.Name "farfield (f=%g)"\n.Domain "Frequency"\n.FieldType "Farfield"\n.MonitorValue "%g"\n'
                                '.Create\nEnd With' % (f, f) for f in FR)))

old = set(ci.running_design_environments())
de = ci.DesignEnvironment.new()
de.set_quiet_mode(True)
print("pid", sorted(set(ci.running_design_environments()) - old), flush=True)
prj = de.new_mws()
prj.save(P)
for k, (cap, code) in enumerate(H, 1):
    prj.model3d.add_to_history("%02d %s" % (k, cap), code)
TMP = os.path.join(OUT, "_o.txt")


def Ev(body, t=3600):
    prj.model3d._execute_vba_code("Sub Main\nDim res As String\n" + body + '\nOpen "%s" For Output As #9\nPrint #9, res\nClose #9\nEnd Sub' % TMP,
                                  timeout=t)
    return open(TMP, encoding="cp1251", errors="replace").read().strip()


if os.environ.get("SHOTS_ONLY"):                       # только построить модель (снимки), без расчёта
    prj.save()
    prj.close()
    de.close()
    sys.exit(0)
t0 = time.time()
if os.environ.get("FW_DC"):
    prj.model3d._execute_vba_code('Sub Main\nWith Solver\n.UseDistributedComputing "True"\n.NetworkComputingStrategy "RunRemote"\nEnd With\nEnd Sub', timeout=600)
    print("DC RunRemote", flush=True)
try:
    prj.model3d.run_solver()
except Exception as e:  # noqa: BLE001
    print("ОШИБКА решателя:", e, flush=True)
    prj.close()
    de.close()
    sys.exit(1)
prj.save()
summ = {"ports": PL, "spec": sp, "solver_s": time.time() - t0, "ff": {}}
print("solver %.0f s" % summ["solver_s"], flush=True)
try:
    lg = open(os.path.join(P[:-4], "Result", "output.txt"), encoding="utf-8", errors="ignore").read()
    summ["mesh_cells"] = (re.findall(r"[Nn]umber of mesh cells[^\d]*([\d,. ]+)", lg) or ["?"])[-1].strip()
except OSError:
    summ["mesh_cells"] = "?"
names = [n for n in Ev('''Dim n As String
res = ""
n = Resulttree.GetFirstChildName("Farfields")
While n <> ""
 res = res & Mid(n, 11) & "|"
 n = Resulttree.GetNextItemName(n)
Wend''').split("|") if re.search(r"f=([\d.]+)", n)]
for nm in names:
    f = re.search(r"f=([\d.]+)", nm).group(1)
    fn = os.path.join(OUT, "ff_%s.txt" % f)
    Ev('''Dim th As Double, ph As Double, i As Long
Dim a1 As Variant, p1 As Variant, a2 As Variant, p2 As Variant
SelectTreeItem "Farfields\\%s"
FarfieldPlot.Reset
FarfieldPlot.SetPlotMode "Efield"
FarfieldPlot.SetScaleLinear "True"
For th = 0 To 180 Step 1
  For ph = 0 To 357 Step 3
    FarfieldPlot.AddListEvaluationPoint th, ph, 0, "spherical", "frequency", "-1"
  Next ph
Next th
FarfieldPlot.CalculateList ""
a1 = FarfieldPlot.GetList("Spherical linear theta abs")
p1 = FarfieldPlot.GetList("Spherical linear theta phase")
a2 = FarfieldPlot.GetList("Spherical linear phi abs")
p2 = FarfieldPlot.GetList("Spherical linear phi phase")
Open "%s" For Output As #2
For i = LBound(a1) To UBound(a1)
  Print #2, CStr(a1(i)) & " " & CStr(p1(i)) & " " & CStr(a2(i)) & " " & CStr(p2(i))
Next i
Close #2
res = "ok"''' % (nm, fn), 1800)
    summ["ff"][f] = {"file": fn}
prj.close()
de.close()
pf = cr.ProjectFile(P, allow_interactive=True)
m3 = pf.get_3d()
summ["s"] = {}
for it in m3.get_tree_items():
    if it.startswith("1D Results\\S-Parameters") or "Efficiencies" in it:
        try:
            r = m3.get_result_item(it)
            summ["s"][it] = {"x": list(r.get_xdata()), "y": [[complex(v).real, complex(v).imag] for v in r.get_ydata()]}
        except Exception as e:  # noqa: BLE001
            summ["s"][it] = str(e)
json.dump(summ, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("готово", NAME, "ячеек", summ["mesh_cells"], "S:", len(summ["s"]), flush=True)
