# Проверка построения модели с вводом кабеля (без расчёта): объёмы тел
import sys
import json
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V
import vivfeed as F
from pathlib import Path

de = V.start_de()
try:
    prj = de.new_mws()
    d = V.ROOT / "runs" / "feed_geom"
    d.mkdir(parents=True, exist_ok=True)
    prj.save(str(d / "feed_geom.cst"), allow_overwrite=True)
    P = dict(F.FBASE)
    import json as _j; P.update(_j.load(open(sys.argv[1]))) if len(sys.argv) > 1 else P.update(nfer=3)
    F.build_feed(prj, P)
    prj.save()
    out = d / "vol.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n Dim h As Integer\n h = FreeFile\n Open "%s" For Output As #h\n'
        ' Dim i As Long\n For i = 0 To Solid.GetNumberOfShapes - 1\n'
        '  Print #h, Solid.GetNameOfShapeFromIndex(i) & " " & Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\n'
        ' Next i\n Close #h\nEnd Sub\n' % out, timeout=600)
    print(out.read_text(errors="replace"))
    prj.close()
finally:
    de.close()
