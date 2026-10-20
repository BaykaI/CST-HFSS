import sys, json, os
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.interface as ci
P = r"C:\Users\koste\HFSS\reshetca2_review\reshetca2.cst"
TMP = r"C:\Users\koste\HFSS\reshetca2_review\_o.txt"
old = set(ci.running_design_environments())
de = ci.DesignEnvironment.new(); de.set_quiet_mode(True)
print("pid", sorted(set(ci.running_design_environments()) - old), flush=True)
prj = de.open_project(P)
def E(body):
    prj.model3d._execute_vba_code("Sub Main\nDim res As String\n" + body + '\nOpen "%s" For Output As #1\nPrint #1, res\nClose #1\nEnd Sub' % TMP, timeout=600)
    return open(TMP, encoding="cp1251", errors="replace").read()
out = {}
out["params"] = E('''Dim i As Long
res = ""
For i = 0 To GetNumberOfParameters - 1
res = res & GetParameterName(i) & "=" & GetParameterSValue(i) & "=" & CStr(GetParameterNValue(i)) & vbLf
Next i''')
out["shapes"] = E('''Dim i As Long, nm As String, x0 As Double, x1 As Double, y0 As Double, y1 As Double, z0 As Double, z1 As Double
res = ""
For i = 0 To Solid.GetNumberOfShapes - 1
nm = Solid.GetNameOfShapeFromIndex(i)
Solid.GetLooseBoundingBoxOfShape nm, x0, x1, y0, y1, z0, z1
res = res & nm & "|" & Solid.GetMaterialNameForShape(nm) & "|" & CStr(Solid.GetVolume(nm)) & "|" & Format(x0,"0.00") & ";" & Format(x1,"0.00") & ";" & Format(y0,"0.00") & ";" & Format(y1,"0.00") & ";" & Format(z0,"0.00") & ";" & Format(z1,"0.00") & vbLf
Next i''')
out["mats"] = E('''res = "eps die=" & CStr(Material.GetEpsilon("die", 0,0,0)) ''') if False else ""
json.dump(out, open("model_dump.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(out["params"]); print(out["shapes"])
prj.close(); de.close()
