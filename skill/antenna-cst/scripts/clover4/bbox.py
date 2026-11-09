import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from crun import *
path = sys.argv[1]
de, prj = open_prj(path)
out = os.path.join(ROOT, "bbox.txt")
names = sys.argv[2].split(",")
body = "Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double\nres = \"\"\n"
for n in names:
    body += f'Solid.GetLooseBoundingBoxOfShape "{n}", x1, x2, y1, y2, z1, z2\nres = res & "{n} " & x1 & " " & x2 & " " & y1 & " " & y2 & " " & z1 & " " & z2 & vbCrLf\n'
print(vba_eval(prj, body, out))
prj.close(); de.close()
