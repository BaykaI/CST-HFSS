# -*- coding: utf-8 -*-
"""Вариант по рисунку пользователя: метаповерхность 4x4 из квадратных колец (шаг p, зазор между кольцами g, ширина кольца s),
патч со срезами углов (сторона Lp, срез c) и щелью вдоль другой диагонали (длина ls, ширина ws_),
питание — язычок шириной wF и длиной wl от нижнего края патча, штырь на конце язычка. Слои и коаксиал — как в ms.py."""
from ms import *
import ms as _ms

PAR2 = dict(GND=60.0, Hs=1.5, t=0.035, Lp=12.23, c=3.86, ls=5.0, ws_=0.5, wF=2.0, wl=2.0, p=7.62, g=0.6, s=1.2,
            R_Coax=2.05, R_Pin=0.65, R_Sh=2.5, Lc=-5.0)
_ms.PAR = PAR2
YF = "-(Lp/2+wl-wF/2)"          # штырь в центре конца язычка


def build2(prj):
    m = prj.model3d
    H = lambda cap, code: m.add_to_history(cap, code)
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    prj.schematic.execute_vba_code("Sub Main()\n" + "".join('StoreDoubleParameter "%s", %r\n' % kv for kv in PAR2.items()) + "End Sub\n")
    H("bg", 'With Background\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\nEnd With\nWith Boundary\n.Xmin "expanded open"\n'
            '.Xmax "expanded open"\n.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\nEnd With')
    H("materials", mat("Cu", 0, 0, 5.8e7) + "\n" + mat("FR4R", 3.9, 0.008) + "\n" + mat("PTFE", 2.1, 0.0002))
    z1, z2, z3, z4, z5 = "t", "t+Hs", "t+Hs+t", "2*t+2*Hs", "3*t+2*Hs"
    g = ("-GND/2", "GND/2")
    H("ground", brick("gnd", "Cu", g, g, ("0", z1)))
    H("sub1", brick("sub1", "FR4R", g, g, (z1, z2)))

    def extr(name, pts, z):
        return ('With Extrude\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "Cu"\n.Mode "Pointlist"\n.Height "t"\n.Twist "0.0"\n'
                '.Taper "0.0"\n.Origin "0.0", "0.0", "%s"\n.Uvector "1.0", "0.0", "0.0"\n.Vvector "0.0", "1.0", "0.0"\n' % (name, z) +
                '.Point "%s", "%s"\n' % pts[0] + "".join('.LineTo "%s", "%s"\n' % q for q in pts[1:]) + '.LineTo "%s", "%s"\n' % pts[0] +
                '.Create\nEnd With')
    pts = [("-Lp/2+c", "-Lp/2"), ("Lp/2", "-Lp/2"), ("Lp/2", "Lp/2-c"), ("Lp/2-c", "Lp/2"), ("-Lp/2", "Lp/2"), ("-Lp/2", "-Lp/2+c")]
    H("patch", extr("patch", pts, z2))
    k = "0.70710678"                                     # щель вдоль диагонали (-x,+y)-(+x,-y), поперёк диагонали срезов
    u = ("(ls/2)*%s" % k, "-(ls/2)*%s" % k)
    n = ("(ws_/2)*%s" % k, "(ws_/2)*%s" % k)
    sl = [("%s+%s" % (u[0], n[0]), "%s+%s" % (u[1], n[1])), ("%s-%s" % (u[0], n[0]), "%s-%s" % (u[1], n[1])),
          ("-(%s)-%s" % (u[0], n[0]), "-(%s)-%s" % (u[1], n[1])), ("-(%s)+%s" % (u[0], n[0]), "-(%s)+%s" % (u[1], n[1]))]
    H("slot", extr("slot", sl, z2).replace('.Material "Cu"', '.Material "Vacuum"') + '\nSolid.Subtract "ant:patch", "ant:slot"')
    H("tab", brick("tab", "Cu", ("-wF/2", "wF/2"), ("-Lp/2-wl", "-Lp/2+0.01"), (z2, z3)) + '\nSolid.Add "ant:patch", "ant:tab"')
    H("sub2", brick("sub2", "FR4R", g, g, (z3, z4)))
    rs = ""
    for i in range(4):
        for j in range(4):
            xc, yc = "(%g)*p" % (i - 1.5), "(%g)*p" % (j - 1.5)
            o, q = "(p-g)/2", "((p-g)/2-s)"
            rs += brick("r%d%d" % (i, j), "Cu", (xc + "-" + o, xc + "+" + o), (yc + "-" + o, yc + "+" + o), (z4, z5)) + "\n"
            rs += brick("h%d%d" % (i, j), "Vacuum", (xc + "-" + q, xc + "+" + q), (yc + "-" + q, yc + "+" + q), (z4, z5)) + "\n"
            rs += 'Solid.Subtract "ant:r%d%d", "ant:h%d%d"\n' % (i, j, i, j)
    H("metasurface rings", rs)
    H("feed", cyl("hole", "Vacuum", "R_Coax", "0", ("0", z1), "0", YF) + '\nSolid.Subtract "ant:gnd", "ant:hole"\n' +
              cyl("ptfe", "PTFE", "R_Coax", "R_Pin", ("Lc", z1), "0", YF) + "\n" +
              cyl("shield", "Cu", "R_Sh", "R_Coax", ("Lc", "0"), "0", YF) + "\n" +
              cyl("pin", "Cu", "R_Pin", "0", ("Lc", z2), "0", YF) + '\nSolid.Insert "ant:sub1", "ant:pin"')
    H("port", 'Pick.ClearAllPicks\nPick.PickFaceFromId "ant:ptfe", "1"\nWith Port\n.Reset\n.PortNumber "1"\n.NumberOfModes "1"\n'
              '.AdjustPolarization "False"\n.ReferencePlaneDistance "0"\n.Coordinates "Picks"\n.Orientation "positive"\n'
              '.PortOnBound "True"\n.ClipPickedPortToBound "False"\n.Create\nEnd With')
    H("freq", 'Solver.FrequencyRange "3", "7.5"')
    H("ff monitors", "".join('With Monitor\n.Reset\n.Name "ff%d"\n.Domain "Frequency"\n.FieldType "Farfield"\n.MonitorValue "%g"\n'
                             '.ExportFarfieldSource "False"\n.UseSubvolume "False"\n.Create\nEnd With\n' % (round(f * 1000), f) for f in FF))
    H("probe", 'With Probe\n.Reset\n.AutoLabel 1\n.Field "efarfield"\n.SetCoordinateSystemType "Spherical"\n.SetPosition1 "0"\n'
               '.SetPosition2 "0"\n.SetPosition3 "100000"\n.Orientation "All"\n.Origin "zero"\n.Create\nEnd With')
    H("solver", 'Mesh.SetCreator "High Frequency"\nWith Solver\n.Method "Hexahedral"\n.CalculationType "TD-S"\n.StimulationPort "All"\n'
                '.StimulationMode "All"\n.SteadyStateLimit "-40"\n.MeshAdaption "False"\n.AutoNormImpedance "True"\n.NormingImpedance "50"\nEnd With')
