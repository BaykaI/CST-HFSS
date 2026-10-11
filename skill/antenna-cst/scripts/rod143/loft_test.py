# -*- coding: utf-8 -*-
"""Проверка: переход прямоугольник 16x8 -> круг D16 через Loft по двум выбранным граням."""
import sys
sys.path.insert(0, r"C:\WORK\rod143")
import rodlib as rl

de = rl.start_de()
prj = de.new_mws()
prj.save(r"C:\WORK\rod143\runs\loft_test.cst", allow_overwrite=True)
H = prj.model3d.add_to_history
V = lambda c: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=300)
H("units", 'With Units\n.SetUnit "Length", "mm"\nEnd With')
V('StoreParameter "Lt", "95"')
H("comp", 'Component.New "ant"')
H("pr", 'With Brick\n.Reset\n.Name "pr"\n.Component "ant"\n.Material "Vacuum"\n.Xrange "-8", "8"\n.Yrange "-4", "4"\n'
  '.Zrange "-Lt-1", "-Lt"\n.Create\nEnd With')
H("pc", 'With Cylinder\n.Reset\n.Name "pc"\n.Component "ant"\n.Material "Vacuum"\n.OuterRadius "8"\n.InnerRadius "0"\n'
  '.Axis "z"\n.Zrange "0", "1"\n.Xcenter "0"\n.Ycenter "0"\n.Segments "0"\n.Create\nEnd With')
H("pick", 'Pick.PickFaceFromPoint "ant:pr", "0", "0", "-Lt"\nPick.PickFaceFromPoint "ant:pc", "0", "0", "0"')
H("loft", 'With Loft\n.Reset\n.Name "cav"\n.Component "ant"\n.Material "Vacuum"\n.Tangency "0.0"\n'
  '.Minimizetwist "true"\n.CreateNew\nEnd With')
fn = r"C:\WORK\rod143\runs\loft_test.txt"
V('Dim h As Integer\nh = FreeFile\nOpen "%s" For Output As #h\nPrint #h, "vol=" & Solid.GetVolume("ant:cav")\n'
  'Close #h' % fn)
print(open(fn).read())
prj.save()
prj.close()
de.close()
