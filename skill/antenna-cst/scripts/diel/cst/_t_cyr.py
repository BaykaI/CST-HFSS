# -*- coding: utf-8 -*-
import cst.interface as ci
from pathlib import Path
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
try:
    prj = de.new_mws()
    prj.save(r"C:\WORK\diel\cst\mech\stand\cyr.cst", allow_overwrite=True)
    prj.model3d.add_to_history("t", 'With Brick\n.Reset\n.Name "Плита"\n.Component "01_Основание"\n.Material "PEC"\n.Xrange "0","1"\n.Yrange "0","1"\n.Zrange "0","1"\n.Create\nEnd With')
    f = Path(r"C:\WORK\diel\cst\mech\stand\cyr.txt")
    prj.schematic.execute_vba_code('Sub Main()\n Dim h As Integer\n h = FreeFile\n Open "%s" For Output As #h\n Print #h, Solid.GetNameOfShapeFromIndex(0) & " V=" & Solid.GetVolume("01_Основание:Плита")\n Close #h\n With STEP\n .Reset\n .FileName "C:\WORK\diel\cst\mech\stand\cyr.stp"\n .WriteAll\n End With\nEnd Sub\n' % f)
    print(f.read_bytes())
finally:
    de.close()
