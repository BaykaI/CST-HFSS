# -*- coding: utf-8 -*-
"""Исправленная копия проекта пользователя reshetca2 -> fixed\\reshetca2_fixed.cst (история автора + правки в конце):
 1) порты: TE11 с принудительной поляризацией E || y (AdjustPolarization, 90°), ориентация zmin;
 2) кольца PEC, закрывающие ступеньку ⌀5,8 -> ⌀7,2 (кольцевая щель r 3,15…3,6 была открыта наружу);
 3) ABS с потерями (ε 2,4, tgδ 0,0055) вместо материала без потерь;
 4) сетка 12 ячеек на λ, мониторы дальнего поля 32; 33; 33,5; 34; 35 ГГц.
  python fix_original.py [run]"""
import json
import os
import re
import shutil
import sys

sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.interface as ci  # noqa: E402

BASE = r"C:\Users\koste\HFSS\reshetca2_review"
D = os.path.join(BASE, "fixed")
shutil.rmtree(D, ignore_errors=True)
os.makedirs(D)
P = os.path.join(D, "reshetca2_fixed.cst")
shutil.copy2(os.path.join(BASE, "reshetca2.cst"), P)
shutil.copytree(os.path.join(BASE, "reshetca2"), P[:-4], ignore=shutil.ignore_patterns("Result", "ModelCache", "Temp", "*.lok"))
H = json.load(open(os.path.join(BASE, "reshetca2", "Model", "3D", "ModelHistory.json"), encoding="utf-8"))
H = H["history"] if isinstance(H, dict) else H
code = lambda h: h["code"] if isinstance(h["code"], str) else "\n".join(h["code"])
ports = []
for h in H:
    c = code(h)
    m = re.search(r'\.PortNumber "(\d+)"', c)
    if m and h["caption"].startswith("define port"):
        g = lambda k: [float(v) for v in re.search(r'\.%s "([-\d.]+)", "([-\d.]+)"' % k, c).groups()]
        ports.append((m.group(1), g("Xrange"), g("Yrange"), g("Zrange")))
exc = [code(h) for h in H if "excitation modes" in h["caption"]][-1]

old = set(ci.running_design_environments())
de = ci.DesignEnvironment.new()
de.set_quiet_mode(True)
print("pid", sorted(set(ci.running_design_environments()) - old), flush=True)
prj = de.open_project(P)
A = prj.model3d.add_to_history
s = "\n".join('Port.Delete "%s"' % p[0] for p in ports) + "\n"
for n, x, y, z in ports:
    s += ('With Port\n.Reset\n.PortNumber "%s"\n.NumberOfModes "1"\n.AdjustPolarization "True"\n.PolarizationAngle "90.0"\n'
          '.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "False"\n'
          '.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n.Zrange "%g", "%g"\n.Create\nEnd With\n') % ((n,) + tuple(x) + tuple(y) + tuple(z))
A("исправление 1: порты TE11 E||y (AdjustPolarization)", s)
s = 'Component.New "fix"\n'
for n, x, y, z in ports:
    xc, yc = (x[0] + x[1]) / 2, (y[0] + y[1]) / 2
    s += ('With Cylinder\n.Reset\n.Name "ring%s"\n.Component "fix"\n.Material "PEC"\n.OuterRadius "d1/2+r"\n.InnerRadius "d2/2"\n.Axis "z"\n'
          '.Zrange "-h1-r", "-h1"\n.Xcenter "%g"\n.Ycenter "%g"\n.Segments "0"\n.Create\nEnd With\n') % (n, xc, yc)
A("исправление 2: кольца, закрывающие ступеньку d2 -> d1", s)
A("исправление 3: ABS с потерями", 'With Material\n.Reset\n.Name "ABS"\n.FrqType "all"\n.Type "Normal"\n.Epsilon "eps"\n.Mu "1"\n'
  '.TanD "0.0055"\n.TanDFreq "34"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.97", "0.77", "0.44"\n.Create\nEnd With\n'
  'Solid.ChangeMaterial "component1:izl1", "ABS"\nSolid.ChangeMaterial "component1_1:izl1", "ABS"')
A("исправление 4: сетка 12 на λ, мониторы, возбуждение",
  'With MeshSettings\n.SetMeshType "Hex"\n.Set "StepsPerWaveNear", "12"\n.Set "StepsPerWaveFar", "12"\nEnd With\n' +
  "\n".join('With Monitor\n.Reset\n.Name "farfield (f=%s)"\n.Domain "Frequency"\n.FieldType "Farfield"\n.MonitorValue "%s"\n.Create\nEnd With' % (f, f)
            for f in ("32", "33", "34")) + "\n" + exc)
prj.save()
if len(sys.argv) > 1 and sys.argv[1] == "run":
    prj.model3d.run_solver()
    prj.save()
    print("solver done", flush=True)
prj.close()
de.close()
print("готово", P)
