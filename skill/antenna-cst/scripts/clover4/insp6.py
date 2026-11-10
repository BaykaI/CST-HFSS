import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crun import *
path = os.path.abspath(sys.argv[1])
de, prj = open_prj(path)
body = '''
Dim i As Long, n As String, x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double
For i = 0 To Solid.GetNumberOfShapes - 1
  n = Solid.GetNameOfShapeFromIndex(i)
  Solid.GetLooseBoundingBoxOfShape n, x1, x2, y1, y2, z1, z2
  res = res & n & " x " & Format(x1,"0.000") & ".." & Format(x2,"0.000") & " y " & Format(y1,"0.000") & ".." & Format(y2,"0.000") & " z " & Format(z1,"0.000") & ".." & Format(z2,"0.000") & vbCrLf
Next i
res = res & "mesh min " & Mesh.GetMinimumEdgeLength & " max " & Mesh.GetMaximumEdgeLength & " nx " & Mesh.GetNx & " ny " & Mesh.GetNy & " nz " & Mesh.GetNz'''
print(vba_eval(prj, body, os.path.join(ROOT, "insp6.txt")))
prj.close(); de.close()
