# -*- coding: utf-8 -*-
"""Список дочерних элементов ветки дерева результатов: lstree.py проект.cst "Farfields" """
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402

p = Path(sys.argv[1])
br = sys.argv[2] if len(sys.argv) > 2 else "Farfields"
de = cell.start_de(clean=False)
prj = de.open_project(str(p))
try:
    f = p.parent / "_tree.txt"
    prj.schematic.execute_vba_code(
        'Sub Main()\n  Dim h As Integer, s As String\n  h = FreeFile\n  Open "%s" For Output As #h\n'
        '  s = Resulttree.GetFirstChildName("%s")\n  Do While s <> ""\n    Print #h, s\n'
        '    s = Resulttree.GetNextItemName(s)\n  Loop\n  Close #h\nEnd Sub\n' % (f, br), timeout=600)
    print(f.read_text(errors="replace"))
finally:
    prj.close()
