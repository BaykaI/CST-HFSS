"""Latching Reggia-Spencer type phase shifter: longitudinally magnetized ferrite ROD on the axis of the
channel waveguide (10 x 5 mm, eps 2.55 filling). The rod flux is closed by external magnetic yokes
("скобы") outside the waveguide walls, so the rod stays in a remanent state M = m*Mr along z after a
current pulse (magnetic memory). The yokes are outside the metal walls and do not enter the RF model.
Reciprocal device: phase is an even function of M, control range m = 0 ... 1.

usage: python ps_rod.py build <de_pid>
       python ps_rod.py run <de_pid> <tag> <m1,m2,...>    (env PS_SET json overrides parameters)
"""
import sys, json, math, cmath
from cstlib import *
from geom import params_vba, mat_dielectric, mat_ferrite, brick, PARAMS

PRJ = os.path.join(ROOT, os.environ.get("PS_PRJ", "PS_rod_yoke.cst"))
PAR = {
    "a": PARAMS["a"], "b": PARAMS["b"], "eps_w": PARAMS["eps_w"],
    "dr": 2.6,      # rod diameter (round rod)
    "wr": 3.5,      # rectangular rod width (x)
    "hr": 5.0,      # rectangular rod height (y); 5 = full waveguide height
    "Lrod": 40.0,   # magnetized (uniform) rod length
    "Lt": 7.0,      # conical matching taper at each end (non-magnetized ferrite)
    "dtip": 0.6,    # taper tip diameter
    "Lin": 6.0,     # feed waveguide on each side
    "eps_f": 15.0, "gL": 2.0, "M4pi": 2200.0, "dHf": 20.0, "Hin": 1.0,
    "mlev": 1.0, "msign": 1.0,
}


def rod_vba(comp, tag, xc, yc, z1):
    """Rod (+tapers) starting at z1: taper Lt, magnetized rod Lrod, taper Lt."""
    zA, zB = f"({z1})", f"({z1})+Lt"
    zC, zD = f"({z1})+Lt+Lrod", f"({z1})+2*Lt+Lrod"
    s = f'''
With Cone
 .Reset
 .Name "tapA{tag}"
 .Component "{comp}"
 .Material "ferdiel"
 .BottomRadius "dtip/2"
 .TopRadius "dr/2"
 .Axis "z"
 .Zrange "{zA}", "{zB}"
 .Xcenter "{xc}"
 .Ycenter "{yc}"
 .Segments "0"
 .Create
End With
With Cylinder
 .Reset
 .Name "rod{tag}"
 .Component "{comp}"
 .Material "ferz{tag}"
 .OuterRadius "dr/2"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "{zB}", "{zC}"
 .Xcenter "{xc}"
 .Ycenter "{yc}"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "tapB{tag}"
 .Component "{comp}"
 .Material "ferdiel"
 .BottomRadius "dr/2"
 .TopRadius "dtip/2"
 .Axis "z"
 .Zrange "{zC}", "{zD}"
 .Xcenter "{xc}"
 .Ycenter "{yc}"
 .Segments "0"
 .Create
End With'''
    return s


ROD_PARTS = ("tapA", "rod", "tapB")


def wedge(name, comp, mat, xc, yc, zbase, ztip, w, h, tip_above):
    """Wedge (triangle in x-z, base width w at zbase, apex at ztip), height h centred at yc."""
    y1 = f"({yc})-({h})/2"
    P1, P2 = (f"({xc})+({w})/2", zbase), (f"({xc})-({w})/2", zbase)
    if not tip_above:
        P1, P2 = P2, P1
    return f'''
With Polygon3D
 .Reset
 .Name "{name}_p"
 .Curve "{name}_c"
 .Point "{xc}", "{y1}", "{ztip}"
 .Point "{P1[0]}", "{y1}", "{P1[1]}"
 .Point "{P2[0]}", "{y1}", "{P2[1]}"
 .Point "{xc}", "{y1}", "{ztip}"
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "{name}"
 .Component "{comp}"
 .Material "{mat}"
 .Thickness "{h}"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "{name}_c:{name}_p"
 .Create
End With'''


def rect_rod_vba(comp, tag, xc, yc, z1):
    """Rectangular rod wr x hr (magnetized, length Lrod) with width-tapered wedges (length Lt) at both ends."""
    zA, zB = f"({z1})", f"({z1})+Lt"
    zC, zD = f"({z1})+Lt+Lrod", f"({z1})+2*Lt+Lrod"
    s = wedge(f"tapA{tag}", comp, "ferdiel", xc, yc, zB, zA, "wr", "hr", tip_above=False)
    s += brick(f"rod{tag}", comp, f"ferz{tag}", f"({xc})-wr/2", f"({xc})+wr/2", f"({yc})-hr/2", f"({yc})+hr/2", zB, zC)
    s += wedge(f"tapB{tag}", comp, "ferdiel", xc, yc, zC, zD, "wr", "hr", tip_above=True)
    return s


def rod_length():
    return "(2*Lt+Lrod)"


def build(de):
    prj = de.new_mws()
    h = Hist(prj)
    h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    h.add("params", params_vba(PAR))
    h.add("materials", mat_dielectric("fill", "eps_w", 0.0005, (0.8, 0.9, 1.0)) +
          mat_dielectric("ferdiel", "eps_f", 0.0003, (0.5, 0.35, 0.35)) +
          mat_ferrite("ferz1", "mlev*M4pi", "0", "0", "msign*Hin"))
    L = f"2*Lin+{rod_length()}"
    h.add("waveguide", brick("wg", "ps", "fill", "-a/2", "a/2", "-b/2", "b/2", "0", L))
    rv = rect_rod_vba if os.environ.get("ROD", "rect") == "rect" else rod_vba
    h.add("rod", rv("ps", "1", "0", "0", "Lin") +
          "".join(f'\nSolid.Insert "ps:wg", "ps:{n}1"' for n in ROD_PARTS))
    h.add("boundaries", '''
With Boundary
 .Xmin "electric"
 .Xmax "electric"
 .Ymin "electric"
 .Ymax "electric"
 .Zmin "electric"
 .Zmax "electric"
End With''')
    for n, (o, z) in enumerate([("zmin", "0"), ("zmax", L)], start=1):
        h.add(f"port{n}", f'''
With Port
 .Reset
 .PortNumber "{n}"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Full"
 .Orientation "{o}"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "{z}", "{z}"
 .Create
End With''')
    h.add("solver", '''
Solver.FrequencyRange "12.5", "16"
ChangeSolverType "HF Time Domain"
With MeshSettings
 .SetMeshType "Hex"
 .Set "Version", 1%
 .Set "StepsPerWaveNear", "20"
 .Set "StepsPerWaveFar", "20"
 .Set "StepsPerBoxNear", "10"
 .Set "StepsPerBoxFar", "1"
End With
With Solver
 .Method "Hexahedral"
 .SteadyStateLimit "-45"
 .StimulationPort "1"
 .StimulationMode "1"
 .AutoNormImpedance "False"
End With''')
    prj.save(PRJ, allow_overwrite=True, include_results=False)
    return prj


def open_prj(pid):
    de = cst.interface.DesignEnvironment.connect(pid)
    for p in de.list_open_projects():
        if os.path.normcase(p) == os.path.normcase(PRJ):
            return de.get_open_project(p)
    for p in de.list_open_projects():
        pr = de.get_open_project(p)
        while pr.model3d.is_solver_running():
            time.sleep(5)
        pr.save(); pr.close()
    return de.open_project(PRJ)


if __name__ == "__main__":
    mode, pid = sys.argv[1], int(sys.argv[2])
    if mode == "build":
        de = cst.interface.DesignEnvironment.connect(pid)
        for p in de.list_open_projects():
            de.get_open_project(p).close()
        prj = build(de)
        print("built", [(s, bbox(prj, s)) for s in ("ps:wg", "ps:rod1", "ps:tapA1", "ps:tapB1")])
        sys.exit()
    tag = sys.argv[3]
    prj = open_prj(pid)
    over = json.loads(os.environ.get("PS_SET", "{}"))
    for k, v in over.items():
        prj.model3d.StoreParameter(k, v)
    prj.model3d.add_to_history("stimulation", f'Solver.StimulationPort "{"All" if os.environ.get("PS_ALL") else "1"}"')
    out_path = os.path.join(ROOT, "results", tag + ".json")
    res = json.load(open(out_path)) if os.path.exists(out_path) else {}
    for m in [float(v) for v in sys.argv[4].split(",")]:
        lev, sg = max(abs(m), 1e-3), (1.0 if m >= 0 else -1.0)
        prj.model3d.StoreParameter("mlev", lev)
        prj.model3d.StoreParameter("msign", sg)
        prj.model3d.full_history_rebuild()
        t0 = time.time()
        prj.model3d.run_solver()
        match = dict(over, mlev=lev, msign=sg)
        r = {"par": over}
        for n in (("S1,1", "S2,1", "S1,2", "S2,2") if os.environ.get("PS_ALL") else ("S1,1", "S2,1")):
            f, y = read_1d(PRJ, f"1D Results\\S-Parameters\\{n}", match=match)
            r["f"] = f
            r[n.replace(",", "").lower()] = [[z.real, z.imag] for z in y]
        res[str(m)] = r
        json.dump(res, open(out_path, "w"))
        i0 = min(range(len(f)), key=lambda i: abs(f[i] - 14.3))
        s21, s11 = complex(*r["s21"][i0]), complex(*r["s11"][i0])
        bd = [abs(complex(*z)) for x, z in zip(f, r["s11"]) if 13.585 <= x <= 15.015]
        print(f"m={m:+.2f} {time.time()-t0:5.0f}s  arg S21={math.degrees(cmath.phase(s21)):8.2f}  "
              f"IL={-20*math.log10(abs(s21)):.2f} dB  S11max(band)={20*math.log10(max(bd)):.1f} dB", flush=True)
    prj.model3d.Save()
