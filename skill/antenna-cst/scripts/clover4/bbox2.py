import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crun import *
path = sys.argv[1]
de, prj = open_prj(path)
out = os.path.join(ROOT, "bbox.txt")
body = '''Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double, i As Long, n As String
res = ""
For i = 0 To Solid.GetNumberOfShapes - 1
n = Solid.GetNameOfShapeFromIndex(i)
Solid.GetLooseBoundingBoxOfShape n, x1, x2, y1, y2, z1, z2
res = res & n & " " & Format(x1,"0.00") & " " & Format(x2,"0.00") & " " & Format(y1,"0.00") & " " & Format(y2,"0.00") & " " & Format(z1,"0.00") & " " & Format(z2,"0.00") & vbCrLf
Next i'''
print(vba_eval(prj, body, out))
prj.close(); de.close()
