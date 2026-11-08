"""Сверка знака КП: значения монитора дальнего поля в зените (разные ключи GetList)."""
import sys, os
sys.path.insert(0, __import__("os").environ.get("CLOVER4_ROOT", __import__("os").path.dirname(__import__("os").path.abspath(__file__))))
from crun import *

path = sys.argv[1]; ff = sys.argv[2]
de, prj = open_prj(path)
out = os.path.join(ROOT, "ffcheck.txt")
keys = ["Spherical linear theta abs", "Spherical linear theta phase", "Spherical linear phi abs",
        "Spherical linear phi phase", "Spherical circular left abs", "Spherical circular right abs",
        "Spherical left abs", "Spherical right abs", "Circular left abs", "Circular right abs",
        "Spherical circular left phase", "Spherical axial ratio", "Spherical abs"]
body = f'''
Dim v As Variant, i As Long, k As Variant, ks As Variant
On Error Resume Next
SelectTreeItem "Farfields\\ff_{ff} [1]"
FarfieldPlot.Reset
FarfieldPlot.SetPlotMode "Directivity"
FarfieldPlot.SetScaleLinear "True"
FarfieldPlot.AddListEvaluationPoint 0, 0, 0, "spherical", "frequency", "-1"
FarfieldPlot.AddListEvaluationPoint 30, 0, 0, "spherical", "frequency", "-1"
FarfieldPlot.AddListEvaluationPoint 30, 90, 0, "spherical", "frequency", "-1"
FarfieldPlot.CalculateList "ff_{ff} [1]"
res = ""
ks = Array("{'", "'.join(keys)}")
For Each k In ks
  Err.Clear
  v = FarfieldPlot.GetList(k)
  If Err.Number = 0 Then
    res = res & k & ": "
    For i = LBound(v) To UBound(v)
      res = res & CStr(v(i)) & " "
    Next i
  Else
    res = res & k & ": ERR"
  End If
  res = res & vbCrLf
Next k'''
print(vba_eval(prj, body, out))
