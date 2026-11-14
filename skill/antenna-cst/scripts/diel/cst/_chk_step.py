# -*- coding: utf-8 -*-
import cst.interface as ci
from pathlib import Path
D = Path(r"C:\WORK\diel\cst\mech\stand2")
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
try:
    prj = de.new_mws()
    prj.save(str(D / "chk.cst"), allow_overwrite=True)
    prj.model3d.add_to_history("import", 'With STEP\n.Reset\n.FileName "%s"\n.Id "1"\n.Healing "1"\n.ImportToActiveCoordinateSystem "True"\n.Read\nEnd With' % (D / "Стенд_16x8_сборка.stp"))
    prj.schematic.execute_vba_code('Sub Main()\n Dim h As Integer, i As Integer\n h = FreeFile\n Open "%s" For Output As #h\n For i = 0 To Solid.GetNumberOfShapes - 1\n Print #h, Solid.GetNameOfShapeFromIndex(i) & "|" & Solid.GetVolume(Solid.GetNameOfShapeFromIndex(i))\n Next i\n Close #h\nEnd Sub\n' % (D / "chk.txt"), timeout=900)
finally:
    de.close()
print((D / "chk.txt").read_text(encoding="cp1251"))
