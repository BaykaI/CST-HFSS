# -*- coding: utf-8 -*-
"""Расчёт копии решётки reshetca2: вариант A (как есть) или B (порты TE11 принудительно E || y).
  python run_var.py A|B   -> run\\<var>\\r2.cst, run\\<var>_out\\*.txt + summary.json"""
import json
import os
import re
import shutil
import sys
import time

sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.interface as ci  # noqa: E402
import cst.results as cr  # noqa: E402

VAR = sys.argv[1]
POST = len(sys.argv) > 2 and sys.argv[2] == "post"
BASE = r"C:\Users\koste\HFSS\reshetca2_review"
D = os.path.join(BASE, "run", VAR)
OUT = os.path.join(BASE, "run", VAR + "_out")
if not POST:
  for p in (D, OUT):
    shutil.rmtree(p, ignore_errors=True)
  os.makedirs(D)
  os.makedirs(OUT)
  shutil.copy2(os.path.join(BASE, "reshetca2.cst"), os.path.join(D, "r2.cst"))
  shutil.copytree(os.path.join(BASE, "reshetca2"), os.path.join(D, "r2"), ignore=shutil.ignore_patterns("Result", "ModelCache", "Temp", "*.lok"))
P = os.path.join(D, "r2.cst")
H = json.load(open(os.path.join(BASE, "reshetca2", "Model", "3D", "ModelHistory.json"), encoding="utf-8"))
H = H["history"] if isinstance(H, dict) else H
code = lambda h: h["code"] if isinstance(h["code"], str) else "\n".join(h["code"])

old = set(ci.running_design_environments())
de = ci.DesignEnvironment.new()
de.set_quiet_mode(True)
print("pid", sorted(set(ci.running_design_environments()) - old), flush=True)
prj = de.open_project(P)
TMP = os.path.join(OUT, "_o.txt")


def E(body, t=3600):
    prj.model3d._execute_vba_code("Sub Main\nDim res As String\n" + body + '\nOpen "%s" For Output As #9\nPrint #9, res\nClose #9\nEnd Sub' % TMP,
                                  timeout=t)
    return open(TMP, encoding="cp1251", errors="replace").read().strip()


FR = ["32", "33", "33.5", "34", "35"]
mon = "\n".join('With Monitor\n.Reset\n.Name "farfield (f=%s)"\n.Domain "Frequency"\n.FieldType "Farfield"\n.MonitorValue "%s"\n.Create\nEnd With' % (f, f)
                for f in ("32", "33", "34"))
if not POST:
  prj.model3d.add_to_history("review: farfield monitors 32/33/34", mon)
if VAR == "B" and not POST:
    ports = []
    for h in H:
        c = code(h)
        m = re.search(r'\.PortNumber "(\d+)"', c)
        if m and h["caption"].startswith("define port"):
            g = lambda k: re.search(r'\.%s "([-\d.]+)", "([-\d.]+)"' % k, c).groups()
            ports.append((m.group(1), g("Xrange"), g("Yrange"), g("Zrange")))
    s = "\n".join('Port.Delete "%s"' % p[0] for p in ports) + "\n"
    for n, x, y, z in ports:
        s += ('With Port\n.Reset\n.PortNumber "%s"\n.NumberOfModes "1"\n.AdjustPolarization "True"\n.PolarizationAngle "90.0"\n'
              '.ReferencePlaneDistance "0"\n.Coordinates "Free"\n.Orientation "zmin"\n.PortOnBound "False"\n'
              '.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n.Zrange "%s", "%s"\n.Create\nEnd With\n') % ((n,) + x + y + z)
    prj.model3d.add_to_history("review: ports TE11 E||y (AdjustPolarization)", s)
    exc = [code(h) for h in H if "excitation modes" in h["caption"]][-1]
    prj.model3d.add_to_history("review: excitation (as in source)", exc)
if not POST:
  t0 = time.time()
  prj.model3d.run_solver()
  prj.save()
  print("solver %.0f s" % (time.time() - t0), flush=True)

# ---------------- результаты
names = E('''Dim n As String
res = ""
n = Resulttree.GetFirstChildName("Farfields")
While n <> ""
 res = res & Mid(n, 11) & "|"
 n = Resulttree.GetNextItemName(n)
Wend''').split("|")
print(names, flush=True)
names = [n for n in names if re.search(r"f=([\d.]+)", n)]
summ = {"ff": {}, "names": names}
for nm in names:
    f = re.search(r"f=([\d.]+)", nm).group(1)
    fn = os.path.join(OUT, "ff_%s.txt" % f)
    r = E('''Dim th As Double, ph As Double, i As Long
Dim a1 As Variant, p1 As Variant, a2 As Variant, p2 As Variant, v As Variant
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
res = ""
Dim md As Variant
For Each md In Array("Directivity", "Gain", "Realized Gain")
  FarfieldPlot.Reset
  FarfieldPlot.SetPlotMode md
  FarfieldPlot.SetScaleLinear "False"
  FarfieldPlot.AddListEvaluationPoint 0, 0, 0, "spherical", "frequency", "-1"
  FarfieldPlot.CalculateList ""
  v = FarfieldPlot.GetList("Spherical abs")
  res = res & CStr(v(0)) & ";"
Next md''' % (nm, fn), 1800)
    d, g, rg = [float(x.replace(",", ".")) for x in r.split(";") if x.strip()]
    summ["ff"][f] = {"file": fn, "D0": d, "G0": g, "RG0": rg}
    print(f, summ["ff"][f], flush=True)
prj.close()
de.close()
pf = cr.ProjectFile(P, allow_interactive=True)
m3 = pf.get_3d()
summ["s"] = {}
for it in m3.get_tree_items():
    if it.startswith("1D Results\\S-Parameters") or it.startswith("1D Results\\Power") or "Balance" in it or "Efficiency" in it:
        try:
            r = m3.get_result_item(it)
            summ["s"][it] = {"x": list(r.get_xdata()), "y": [[complex(v).real, complex(v).imag] for v in r.get_ydata()]}
        except Exception as e:  # noqa: BLE001
            summ["s"][it] = str(e)
json.dump(summ, open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("готово", VAR, len(summ["s"]), flush=True)
