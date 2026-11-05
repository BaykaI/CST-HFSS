# -*- coding: utf-8 -*-
"""Патч со срезанными углами под метаповерхностью 4x4 (по Ta, Park, IEEE TAP 2015), пакет слоёв исходника:
земля 60x60, FR-4 1,5 (eps 3,9 tgd 0,008), питаемый патч Lp со срезами c (углы +x+y и -x-y), FR-4 1,5, решётка 4x4: шаг p, пластина w.
Питание — коаксиал PTFE (как в исходнике) в (0, -d), штырь до патча."""
import sys, os, time, json, glob
sys.stdout.reconfigure(encoding="utf-8")
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2026\AMD64\python_cst_libraries")
import numpy as np
import cst.interface as ci, cst.results as cr
D = r"C:\WORK\stacked15\ms"
PAR = dict(GND=60.0, Hs=1.5, t=0.035, Lp=11.5, c=2.0, d=2.5, p=7.0, w=6.4, R_Coax=2.05, R_Pin=0.65, R_Sh=2.5, Lc=-5.0)
FF = [4.9, 5.0, 5.1, 5.2, 5.3]


def mat(name, eps, tand, kappa=None):
    if kappa:
        return ('With Material\n.Reset\n.Name "%s"\n.Folder ""\n.Type "Lossy metal"\n.SetMaterialUnit "GHz", "mm"\n.Mu "1.0"\n'
                '.Kappa "%g"\n.Rho "8930.0"\n.Colour "1", "0.6", "0.2"\n.Create\nEnd With' % (name, kappa))
    return ('With Material\n.Reset\n.Name "%s"\n.Folder ""\n.Type "Normal"\n.SetMaterialUnit "GHz", "mm"\n.Epsilon "%g"\n.Mu "1"\n'
            '.TanD "%g"\n.TanDFreq "5.0"\n.TanDGiven "True"\n.TanDModel "ConstTanD"\n.Colour "0.2", "0.6", "0.3"\n.Create\nEnd With'
            % (name, eps, tand))


def brick(n, m, x, y, z):
    return ('With Brick\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n.Xrange "%s", "%s"\n.Yrange "%s", "%s"\n'
            '.Zrange "%s", "%s"\n.Create\nEnd With' % ((n, m) + x + y + z))


def cyl(n, m, ro, ri, z, xc, yc):
    return ('With Cylinder\n.Reset\n.Name "%s"\n.Component "ant"\n.Material "%s"\n.OuterRadius "%s"\n.InnerRadius "%s"\n.Axis "z"\n'
            '.Zrange "%s", "%s"\n.Xcenter "%s"\n.Ycenter "%s"\n.Segments "0"\n.Create\nEnd With' % ((n, m, ro, ri) + z + (xc, yc)))


def build(prj):
    m = prj.model3d
    H = lambda cap, code: m.add_to_history(cap, code)
    H("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    prj.schematic.execute_vba_code("Sub Main()\n" + "".join('StoreDoubleParameter "%s", %r\n' % kv for kv in PAR.items()) + "End Sub\n")
    H("bg", 'With Background\n.Type "Normal"\n.Epsilon "1.0"\n.Mu "1.0"\nEnd With\nWith Boundary\n.Xmin "expanded open"\n'
            '.Xmax "expanded open"\n.Ymin "expanded open"\n.Ymax "expanded open"\n.Zmin "expanded open"\n.Zmax "expanded open"\nEnd With')
    H("materials", mat("Cu", 0, 0, 5.8e7) + "\n" + mat("FR4R", 3.9, 0.008) + "\n" + mat("PTFE", 2.1, 0.0002))
    z1, z2, z3, z4, z5 = "t", "t+Hs", "t+Hs+t", "2*t+2*Hs", "3*t+2*Hs"
    g = ("-GND/2", "GND/2")
    H("ground", brick("gnd", "Cu", g, g, ("0", z1)))
    H("sub1", brick("sub1", "FR4R", g, g, (z1, z2)))
    pts = [("-Lp/2+c", "-Lp/2"), ("Lp/2", "-Lp/2"), ("Lp/2", "Lp/2-c"), ("Lp/2-c", "Lp/2"), ("-Lp/2", "Lp/2"), ("-Lp/2", "-Lp/2+c")]
    H("patch", 'With Extrude\n.Reset\n.Name "patch"\n.Component "ant"\n.Material "Cu"\n.Mode "Pointlist"\n.Height "t"\n.Twist "0.0"\n'
               '.Taper "0.0"\n.Origin "0.0", "0.0", "%s"\n.Uvector "1.0", "0.0", "0.0"\n.Vvector "0.0", "1.0", "0.0"\n' % z2 +
               '.Point "%s", "%s"\n' % pts[0] + "".join('.LineTo "%s", "%s"\n' % q for q in pts[1:]) + '.LineTo "%s", "%s"\n' % pts[0] +
               '.Create\nEnd With')
    H("sub2", brick("sub2", "FR4R", g, g, (z3, z4)))
    ms = ""
    for i in range(4):
        for j in range(4):
            xc, yc = "(%g)*p" % (i - 1.5), "(%g)*p" % (j - 1.5)
            ms += brick("ms%d%d" % (i, j), "Cu", (xc + "-w/2", xc + "+w/2"), (yc + "-w/2", yc + "+w/2"), (z4, z5)) + "\n"
    H("metasurface", ms)
    H("feed", cyl("hole", "Vacuum", "R_Coax", "0", ("0", z1), "0", "-d") + '\nSolid.Subtract "ant:gnd", "ant:hole"\n' +
              cyl("ptfe", "PTFE", "R_Coax", "R_Pin", ("Lc", z1), "0", "-d") + "\n" +
              cyl("shield", "Cu", "R_Sh", "R_Coax", ("Lc", "0"), "0", "-d") + "\n" +
              cyl("pin", "Cu", "R_Pin", "0", ("Lc", z2), "0", "-d") + '\nSolid.Insert "ant:sub1", "ant:pin"')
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


def run(prj, P, p, log=None):
    q = dict(PAR)
    q.update(p)
    prj.schematic.execute_vba_code("Sub Main()\n" + "".join('StoreDoubleParameter "%s", %r\n' % kv for kv in q.items()) +
                                   "RebuildOnParametricChange False, False\nEnd Sub\n", timeout=600)
    t0 = time.time()
    prj.model3d.run_solver()
    dt = time.time() - t0
    prj.save()
    r = read(P, q)
    r["t"] = dt
    r["params"] = q
    if log:
        open(log, "a", encoding="utf-8").write(json.dumps({k: v for k, v in r.items() if k not in ("f", "vswr", "fp", "ar")}) + "\n")
    return r


def read(P, q):
    m3 = cr.ProjectFile(P, allow_interactive=True).get_3d()

    def get(tp):                               # прогон ищется по совпадению параметров (CST берёт повторы из кэша)
        ids = m3.get_run_ids(tp)
        ok = [i for i in ids if i > 0 and all(abs(float(m3.get_parameter_combination(i).get(k, 1e9)) - v) < 1e-6 for k, v in q.items())]
        it = m3.get_result_item(tp, run_id=max(ok))
        return np.array(it.get_xdata()), np.array([complex(z) for z in it.get_ydata()])
    f, s = get("1D Results\\S-Parameters\\S1,1")
    a = abs(s)
    vswr = (1 + a) / (1 - a)
    base = "1D Results\\Probes\\E-Farfield\\E_Field (Farfield) (Spherical) (0 0 100000)(%s) [1]"
    fp, Et = get(base % "Theta")
    _, Ep = get(base % "Phi")
    ER, EL = abs(Et + 1j * Ep), abs(Et - 1j * Ep)
    ar = 20 * np.log10((ER + EL) / np.maximum(abs(ER - EL), 1e-30))
    band = (f >= 4.9) & (f <= 5.3)
    bp = (fp >= 4.9) & (fp <= 5.1)
    b3 = (fp >= 4.9) & (fp <= 5.3)
    return dict(f=f, vswr=vswr, fp=fp, ar=ar, vmax=float(vswr[band].max()), armax=float(ar[bp].max()), armax53=float(ar[b3].max()),
                arp={x: float(np.interp(x, fp, ar)) for x in (4.9, 5.0, 5.1, 5.2, 5.3)},
                sense="L" if np.interp(5.0, fp, EL) > np.interp(5.0, fp, ER) else "R")


def bands(r):
    def w(x, y, lev):
        m = (y <= lev) & (x > 3.5) & (x < 7.2)
        if not m.any():
            return "нет"
        xs = x[m]
        segs = np.split(xs, np.where(np.diff(xs) > 0.02)[0] + 1)
        s = max(segs, key=lambda s: s[-1] - s[0])
        return "%.2f–%.2f" % (s[0], s[-1])
    return "КСВН≤1,5: %s | AR≤3,1: %s" % (w(r["f"], r["vswr"], 1.5), w(r["fp"], r["ar"], 3.1))


def line(r):
    return "КСВН≤%.2f AR(4,9–5,1)≤%.1f AR(4,9–5,3)≤%.1f %s | %s | %.0f с" % (
        r["vmax"], r["armax"], r["armax53"], r["sense"], bands(r), r["t"])
