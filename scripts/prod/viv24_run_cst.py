# -*- coding: utf-8 -*-
"""Расчёт Вивальди 2,4 ГГц в СВОЕЙ копии проекта (CST 2026, FD-решатель разработчика, тетраэдры, адаптация сетки).
Копия: C:\\WORK\\prod\\viv24\\run\\<tag>\\Vivaldi_2.4GHz_91x171.cst (из сконвертированной копии conv\\).
В историю добавляется: диапазон 1,4-3,4 ГГц (как у измерения s1p), мониторы дальнего поля 1,4...3,4 ГГц шаг 0,1.
Опции: h_diel=1.43  eps=4.6  tand=0.02  adapt=fine (MaxDeltaS 0,01, мин. 4 прохода)
  run_cst.py tag [опции]"""
import atexit
import json
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

ROOT = Path(r"C:\WORK\prod\viv24")
NAME = "Vivaldi_2.4GHz_91x171"
TAG = sys.argv[1]
OPT = dict(a.split("=", 1) for a in sys.argv[2:])
D = ROOT / "run" / TAG
FMIN, FMAX = 1.4, 3.4
FF = [round(1.4 + 0.1 * i, 1) for i in range(21)]

if D.exists():
    shutil.rmtree(D)
D.mkdir(parents=True)
shutil.copy2(ROOT / "conv" / "Vivaldi_freq.cst", D / (NAME + ".cst"))
shutil.copytree(ROOT / "conv" / "Vivaldi_freq", D / NAME)
for p in (D / NAME).rglob("*.lok"):
    p.unlink()

t0 = time.time()
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
atexit.register(de.close)
(D / "pid.txt").write_text(str(de.pid()))
prj = de.open_project(str(D / (NAME + ".cst")))
H = prj.model3d.add_to_history
V = lambda code, t=600: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)

if "h_diel" in OPT:
    V('StoreParameter "h_diel", "%s"\nRebuildOnParametricChange False, True' % OPT["h_diel"], 1800)
if "eps" in OPT or "tand" in OPT:
    eps, tand = OPT.get("eps", "4.3"), OPT.get("tand", "0.025")
    H("define material: FR-4 (lossy)", '''With Material
     .Reset
     .Name "FR-4 (lossy)"
     .Folder ""
     .FrqType "all"
     .Type "Normal"
     .SetMaterialUnit "GHz", "mm"
     .Epsilon "%s"
     .Mu "1.0"
     .Kappa "0.0"
     .TanD "%s"
     .TanDFreq "10.0"
     .TanDGiven "True"
     .TanDModel "ConstTanD"
     .KappaM "0.0"
     .TanDM "0.0"
     .TanDMFreq "0.0"
     .TanDMGiven "False"
     .TanDMModel "ConstKappa"
     .DispModelEps "None"
     .DispModelMu "None"
     .DispersiveFittingSchemeEps "General 1st"
     .DispersiveFittingSchemeMu "General 1st"
     .UseGeneralDispersionEps "False"
     .UseGeneralDispersionMu "False"
     .Rho "0.0"
     .ThermalType "Normal"
     .ThermalConductivity "0.3"
     .SetActiveMaterial "all"
     .Colour "0.94", "0.82", "0.76"
     .Wireframe "False"
     .Transparency "0"
     .Create
End With''' % (eps, tand))
H("define frequency range", 'Solver.FrequencyRange "%g", "%g"' % (FMIN, FMAX))
for f in FF:
    if abs(f - 2.4) < 1e-9:
        continue
    H("define farfield monitor: farfield (f=%g)" % f, '''With Monitor
     .Reset
     .Name "farfield (f=%g)"
     .Domain "Frequency"
     .FieldType "Farfield"
     .MonitorValue "%g"
     .ExportFarfieldSource "False"
     .UseSubvolume "False"
     .Coordinates "Structure"
     .SetSubvolume "-45.5", "45.5", "0", "170.88", "-2.75", "2.75"
     .SetSubvolumeOffset "10", "10", "10", "10", "10", "10"
     .SetSubvolumeInflateWithOffset "False"
     .SetSubvolumeOffsetType "FractionOfWavelength"
     .EnableNearfieldCalculation "True"
     .Create
End With''' % (f, f))
if OPT.get("adapt") == "fine":
    H("set 3d mesh adaptation properties (fine)", '''With MeshAdaption3D
    .SetType "HighFrequencyTet"
    .SetAdaptionStrategy "ExpertSystem"
    .MinPasses "4"
    .MaxPasses "20"
    .ClearStopCriteria
    .RemoveAllUserDefinedStopCriteria
    .AddStopCriterion "All S-Parameters", "0.01", "2", "True"
    .AddStopCriterion "Portmode kz/k0", "0.005", "2", "True"
End With''')
prj.save()
V('Dim h As Integer\nh = FreeFile\nOpen "%s" For Output As #h\nPrint #h, "h_diel=" & RestoreParameter("h_diel") & " solids=" & Solid.GetNumberOfShapes'
  ' & " fmin=" & Solver.GetFmin & " fmax=" & Solver.GetFmax\nClose #h' % (D / "check.txt"))
print("подготовка:", (D / "check.txt").read_text(errors="replace").strip(), "%.0f с" % (time.time() - t0), flush=True)
t1 = time.time()
prj.modeler.run_solver()
prj.save()
dt = time.time() - t1
json.dump(dict(tag=TAG, opt=OPT, solver_s=dt, ff=FF), open(D / "run.json", "w", encoding="utf-8"), ensure_ascii=False)
print("расчёт завершён за %.1f мин" % (dt / 60), flush=True)
prj.close()
