# -*- coding: utf-8 -*-
"""Проверка геометрии ТЕМ-рупора: построить без расчёта и вывести габариты пластин."""
import sys
sys.path.insert(0, r"C:\WORK\viv7kv")
import tem as T
V = T.V
de = V.start_de()
try:
    prj = de.new_mws()
    prj.save(r"C:\WORK\viv7kv\runs\_temchk.cst", allow_overwrite=True)
    T.build(prj, dict(T.P0))
    out = r"C:\WORK\viv7kv\runs\_temchk_bb.txt"
    prj.schematic.execute_vba_code('Sub Main()\nDim h As Integer\nh = FreeFile\nOpen "%s" For Output As #h\n'
        'Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double\n'
        'Solid.GetLooseBoundingBoxOfShape "ant:top", x1, x2, y1, y2, z1, z2\nPrint #h, "top " & x1 & " " & x2 & " " & y1 & " " & y2 & " " & z1 & " " & z2\n'
        'Solid.GetLooseBoundingBoxOfShape "ant:bot", x1, x2, y1, y2, z1, z2\nPrint #h, "bot " & x1 & " " & x2 & " " & y1 & " " & y2 & " " & z1 & " " & z2\n'
        'Close #h\nEnd Sub\n' % out, timeout=300)
    print(open(out).read())
    prj.close()
finally:
    de.close()
