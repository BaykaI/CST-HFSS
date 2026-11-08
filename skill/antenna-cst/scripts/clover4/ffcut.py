"""Расчёт + сечения ДН (RHCP/LHCP, реализованное усиление, дБи) в той же сессии, что решатель.
usage: python ffcut.py <path.cst> <params.json|-> f1,f2,...   -> <path>_cuts.json"""
import sys, os, json
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from crun import *

path = sys.argv[1]
freqs = sys.argv[3].split(",")
de, prj = open_prj(path)
if sys.argv[2] != "-":
    set_params(prj, json.load(open(sys.argv[2])))
solve(prj)
prj.save()
out = {}
tmp = os.path.join(ROOT, "ffcut_tmp.txt")
for f in freqs:
    for phi in (0, 90):
        body = f'''
Dim v As Variant, w As Variant, i As Long, th As Double
SelectTreeItem "Farfields\\ff_{f} [1]"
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
FarfieldPlot.CalculateList "ff_{f} [1]"
v = FarfieldPlot.GetList("Spherical circular right abs")
w = FarfieldPlot.GetList("Spherical circular left abs")
res = ""
For i = LBound(v) To UBound(v)
  res = res & CStr(v(i)) & " " & CStr(w(i)) & ";"
Next i'''
        r = vba_eval(prj, body, tmp)
        vals = [tuple(float(x.replace(",", ".")) for x in s.split()) for s in r.split(";") if s.strip()]
        out[f"{f}_{phi}"] = vals
json.dump(out, open(os.path.splitext(path)[0] + "_cuts.json", "w"))
for key, vals in out.items():
    n = len(vals); i0 = n // 2
    print(key, "RHCP зенит %.2f дБи, LHCP зенит %.2f, RHCP назад %.2f, LHCP назад %.2f" %
          (vals[i0][0], vals[i0][1], vals[0][0], vals[0][1]))
