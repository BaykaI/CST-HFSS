# -*- coding: utf-8 -*-
"""Объёмы тел и число портов готового проекта: chk_prj.py путь.cst [img]"""
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402

p = Path(sys.argv[1])
de = cell.start_de(clean=False)
prj = de.open_project(str(p))
try:
    print(cell.check(prj, p.parent))
    f = p.parent / "_ports.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n Dim n As Long, h As Integer\n Port.StartPortNumberIteration\n'
        ' Do While Port.GetNextPortNumber >= 0\n  n = n + 1\n  If n > 5000 Then Exit Do\n Loop\n'
        ' h = FreeFile\n Open "%s" For Output As #h\n Print #h, "портов " & n\n Close #h\nEnd Sub\n' % f, timeout=600)
    print(f.read_text(errors="replace"))
    if len(sys.argv) > 2:
        img = p.parent / "img"
        img.mkdir(exist_ok=True)
        for comp, nm in (("metal", "metal"),):
            prj.schematic.execute_vba_code(
                'Sub Main()\n SelectTreeItem "Components\\%s"\n Plot.DrawBox False\n Plot.RestoreView "Front"\n'
                ' Plot.ZoomToStructure\n Plot.Update\n Plot.ExportImage "%s", 1600, 1200\nEnd Sub\n'
                % (comp, img / ("%s.png" % nm)), timeout=600)
finally:
    prj.close()
