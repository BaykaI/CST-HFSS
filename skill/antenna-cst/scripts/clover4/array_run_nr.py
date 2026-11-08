"""Расчёт решётки: S-матрица 4x4 + встроенные ДН (RHCP/LHCP) каждой антенны на её частоте, в одной сессии CST.
-> final/array4.json"""
import sys, os, json, time
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from crun import *

PRJ = os.path.join(ROOT, "clover_array_nr.cst")
F0 = {1: 1.225, 2: 1.58, 3: 2.4, 4: 5.1}
BANDS = {1: (1.15, 1.30), 2: (1.55, 1.61), 3: (2.30, 2.50), 4: (5.00, 5.20)}
de, prj = open_prj(PRJ)
t0 = time.time()
print("старт решателя", time.strftime("%H:%M:%S"), flush=True)
prj.model3d.run_solver()
prj.save()
print(f"расчёт {time.time() - t0:.0f} с", flush=True)
pf = cst.results.ProjectFile(PRJ, allow_interactive=True)
m3 = pf.get_3d()
res = {"S": {}, "cuts": {}}
for i in range(1, 5):
    for j in range(1, 5):
        tp = f"1D Results\\S-Parameters\\S{i},{j}"
        try:
            it = m3.get_result_item(tp)
            res["S"][f"{i}{j}"] = [list(it.get_xdata()), [[complex(v).real, complex(v).imag] for v in it.get_ydata()]]
        except Exception as e:
            print("нет", tp, e)
tmp = os.path.join(ROOT, "ffcut_arr.txt")
for k, f in F0.items():
    ff = f"ff_{f:g} [{k}]"
    for phi in (0, 90):
        body = f'''
Dim v As Variant, w As Variant, i As Long, th As Double
SelectTreeItem "Farfields\\{ff}"
FarfieldPlot.Reset
FarfieldPlot.SetPlotMode "Realized Gain"
FarfieldPlot.SetScaleLinear "False"
For th = -180 To 180 Step 2
  If th < 0 Then
    FarfieldPlot.AddListEvaluationPoint -th, {phi}+180, 0, "spherical", "frequency", "-1"
  Else
    FarfieldPlot.AddListEvaluationPoint th, {phi}, 0, "spherical", "frequency", "-1"
  End If
Next th
FarfieldPlot.CalculateList "{ff}"
v = FarfieldPlot.GetList("Spherical circular right abs")
w = FarfieldPlot.GetList("Spherical circular left abs")
res = ""
For i = LBound(v) To UBound(v)
  res = res & CStr(v(i)) & " " & CStr(w(i)) & ";"
Next i'''
        try:
            r = vba_eval(prj, body, tmp)
            res["cuts"][f"{k}_{phi}"] = [[float(x.replace(",", ".")) for x in q.split()] for q in r.split(";") if q.strip()]
        except Exception as e:
            print("ДН", k, phi, e)
json.dump(res, open(os.path.join(ROOT, "final", "array_nr.json"), "w"))
print("ГОТОВО", flush=True)
