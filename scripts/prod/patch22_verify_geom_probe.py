# -*- coding: utf-8 -*-
import os, cst.interface as ci
W = r"C:\WORK\prod\patch22\verify_geom"
a0, a, c1, c2, w1, w2, a1, a2, b1, b2 = 1.0764888906446, 36.733595560065, 6.6649052929553, 5.285987095954, 1.9899550147186, 2.6062952959186, 7.0651888394622, 16.445229997111, 6.4940212974691, 18.957532933057
xb1 = a0 + a/2 - c1; xb2 = a0 - a/2 + c2
pts = [("U1 base centre (slot)", xb1, 0), ("beyond U1 base outer edge (Cu)", xb1 + w1/2 + 0.15, 0), ("inside U1 base inner edge (slot)", xb1 + w1/2 - 0.15, 0),
       ("U1 arm end inside (slot)", xb1 - a1 + 0.15, b1/2), ("U1 arm end outside (Cu)", xb1 - a1 - 0.15, b1/2),
       ("U2 base centre (slot)", xb2, 0), ("U2 base outer -0.15 (Cu)", xb2 - w2/2 - 0.15, 0), ("U2 arm end inside (slot)", xb2 + a2 - 0.15, b2/2),
       ("U2 arm end outside (Cu)", xb2 + a2 + 0.15, b2/2), ("U2 arm outer edge +0.15 (Cu)", 0, b2/2 + w2/2 + 0.15), ("U2 arm outer edge -0.15 (slot)", 0, b2/2 + w2/2 - 0.15),
       ("U1 arm inner edge -0.15 (Cu)", 9, b1/2 - w1/2 - 0.15), ("pin (Cu)", 0, 0)]
vb = ['Sub Main()', ' Dim v0 As Double, v1 As Double', ' Open "%s" For Output As #1' % os.path.join(W, "probe.txt")]
for i, (nm, x, y) in enumerate(pts):
    vb += ['With Transform', ' .Reset', ' .Name "component1:solid2"', ' .Vector "0", "0", "0"', ' .UsePickedPoints "False"', ' .InvertPickedPoints "False"',
           ' .MultipleObjects "True"', ' .GroupObjects "False"', ' .Repetitions "1"', ' .MultipleSelection "False"', ' .Destination ""', ' .Material ""', ' .Transform "Shape", "Translate"', 'End With',
           ' v0 = Solid.GetVolume("component1:solid2_1")',
           'With Brick', ' .Reset', ' .Name "pr%d"' % i, ' .Component "component1"', ' .Material "Vacuum"',
           ' .Xrange "%.6f", "%.6f"' % (x - 0.05, x + 0.05), ' .Yrange "%.6f", "%.6f"' % (y - 0.05, y + 0.05), ' .Zrange "10.9", "11.2"', ' .Create', 'End With',
           ' Solid.Subtract "component1:solid2_1", "component1:pr%d"' % i,
           ' v1 = Solid.GetVolume("component1:solid2_1")',
           ' Print #1, "%s|%.4f|%.4f|" & CStr(v0 - v1)' % (nm, x, y),
           ' Solid.Delete "component1:solid2_1"']
vb += [' Close #1', 'End Sub']
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
try:
    prj = de.open_project(os.path.join(W, "bas_empty", "bas_empty.cst"))
    prj.schematic.execute_vba_code("\n".join(vb) + "\n", timeout=600)
    prj.close()
finally:
    de.close()
print(open(os.path.join(W, "probe.txt")).read())
