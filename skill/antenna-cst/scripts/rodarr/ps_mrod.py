"""Latching Reggia-Spencer phase shifter on a METALLIZED FERRITE ROD with external magnetic yokes (скобы).
The ferrite rod (wf x bs cross-section, eps 15) is itself the waveguide (plated walls); the yokes clamp the
rod ends outside the metal and close the longitudinal flux -> remanent state M = m*Mr along z.
bs is chosen so that the cross-polarized TE01 mode of the rod is just below cutoff (~16.8 GHz), which gives
the strong reciprocal R-S phase shift without trapped-mode resonances.

Layout along z (ports in the channel waveguide 10 x 5 mm, eps 2.55):
  Lin | E-plane taper 5 -> bs (Lh) | tr1 (eps_t1, L1) | tr2 (eps_t2, L2) | rod (Lf, closed walls wf) | mirror
Transformers are wf wide, full reduced height, inside the 10-mm wide reduced-height guide.

usage: python ps_mrod.py build <pid> | run <pid> <tag> <m,...>   (env PS_SET overrides)"""
import sys, json, math, cmath
from cstlib import *
from geom import params_vba, mat_dielectric, mat_ferrite, brick, PARAMS

PRJ = os.path.join(ROOT, "PS_mrod_yoke.cst")
PAR = {
    "a": PARAMS["a"], "b": PARAMS["b"], "eps_w": PARAMS["eps_w"],
    "bs": 2.3, "wf": 4.0, "Lh": 8.0,
    "eps_t1": 3.9, "L1": 3.35, "eps_t2": 9.6, "L2": 2.0,
    "Lf": 40.0, "Lin": 5.0,
    "eps_f": 15.0, "gL": 2.0, "M4pi": 2200.0, "dHf": 20.0, "Hin": 1.0,
    "mlev": 1.0, "msign": 1.0,
}
# z stations
Z1 = "Lin"                          # start of E-plane taper
Z2 = "Lin+Lh"                       # reduced height starts
Z3 = "Lin+Lh+L1"
Z4 = "Lin+Lh+L1+L2"                 # rod (closed walls) starts
Z5 = "Lin+Lh+L1+L2+Lf"
Z6 = "Lin+Lh+2*L2+L1+Lf"
Z7 = "Lin+Lh+2*(L1+L2)+Lf"
Z8 = "Lin+2*Lh+2*(L1+L2)+Lf"
ZE = "2*Lin+2*Lh+2*(L1+L2)+Lf"


def pec_wedge(name, top, z_wide, z_narrow, narrow_after):
    """PEC triangular prism reducing the height from b (at z_wide) to bs (at z_narrow), top or bottom.
    narrow_after: True if z_narrow > z_wide. Points ordered so that the extrusion goes along +x."""
    y0, y1 = ("b/2", "bs/2") if top else ("-b/2", "-bs/2")
    P0, P1, P2 = (y0, z_wide), (y0, z_narrow), (y1, z_narrow)
    # cross_x = -(z_narrow - z_wide) * (y1 - y0)
    sign = (-1 if narrow_after else 1) * (-1 if top else 1)
    order = [P0, P1, P2] if sign > 0 else [P0, P2, P1]
    s = f'''
With Polygon3D
 .Reset
 .Name "{name}_p"
 .Curve "{name}_c"'''
    for y, z in order + [order[0]]:
        s += f'\n .Point "-a/2", "{y}", "{z}"'
    s += f'''
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "{name}"
 .Component "ps"
 .Material "PEC"
 .Thickness "a"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "{name}_c:{name}_p"
 .Create
End With'''
    return s


def build(de):
    prj = de.new_mws()
    h = Hist(prj)
    h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    h.add("params", params_vba(PAR))
    h.add("materials", mat_dielectric("fill", "eps_w", 0.0005, (0.8, 0.9, 1.0)) +
          mat_dielectric("tr1", "eps_t1", 0.0003, (0.6, 0.6, 0.9)) +
          mat_dielectric("tr2", "eps_t2", 0.0003, (0.4, 0.4, 0.8)) +
          mat_ferrite("ferz1", "mlev*M4pi", "0", "0", "msign*Hin"))
    h.add("guide", brick("wg", "ps", "fill", "-a/2", "a/2", "-b/2", "b/2", "0", ZE))
    # height reduction: tapers + flat PEC slabs above/below the reduced-height section
    s = pec_wedge("wT1", True, Z1, Z2, True) + pec_wedge("wB1", False, Z1, Z2, True)
    s += pec_wedge("wT2", True, Z8, Z7, False) + pec_wedge("wB2", False, Z8, Z7, False)
    s += brick("pT", "ps", "PEC", "-a/2", "a/2", "bs/2", "b/2", Z2, Z7)
    s += brick("pB", "ps", "PEC", "-a/2", "a/2", "-b/2", "-bs/2", Z2, Z7)
    # transformers and the metallized ferrite rod (side PEC closes the rod section)
    s += brick("t1a", "ps", "tr1", "-wf/2", "wf/2", "-bs/2", "bs/2", Z2, Z3)
    s += brick("t2a", "ps", "tr2", "-wf/2", "wf/2", "-bs/2", "bs/2", Z3, Z4)
    s += brick("rod", "ps", "ferz1", "-wf/2", "wf/2", "-bs/2", "bs/2", Z4, Z5)
    s += brick("t2b", "ps", "tr2", "-wf/2", "wf/2", "-bs/2", "bs/2", Z5, Z6)
    s += brick("t1b", "ps", "tr1", "-wf/2", "wf/2", "-bs/2", "bs/2", Z6, Z7)
    s += brick("sL", "ps", "PEC", "-a/2", "-wf/2", "-bs/2", "bs/2", Z4, Z5)
    s += brick("sR", "ps", "PEC", "wf/2", "a/2", "-bs/2", "bs/2", Z4, Z5)
    h.add("structure", s)
    h.add("insert", "".join(f'\nSolid.Insert "ps:wg", "ps:{n}"' for n in
                            ("wT1", "wB1", "wT2", "wB2", "pT", "pB", "t1a", "t2a", "rod", "t2b", "t1b", "sL", "sR")))
    h.add("boundaries", '''
With Boundary
 .Xmin "electric"
 .Xmax "electric"
 .Ymin "electric"
 .Ymax "electric"
 .Zmin "electric"
 .Zmax "electric"
End With''')
    for n, (o, z) in enumerate([("zmin", "0"), ("zmax", ZE)], start=1):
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


if __name__ == "__main__":
    mode, pid = sys.argv[1], int(sys.argv[2])
    if mode == "build":
        de = cst.interface.DesignEnvironment.connect(pid)
        for p in de.list_open_projects():
            pr = de.get_open_project(p)
            while pr.model3d.is_solver_running():
                time.sleep(5)
            pr.save(); pr.close()
        prj = build(de)
        print("built", [(s, bbox(prj, s)) for s in ("ps:wg", "ps:wT1", "ps:wB2", "ps:rod", "ps:sL", "ps:t1a", "ps:t1b")])
        sys.exit()
    print("run with:  PS_PRJ=PS_mrod_yoke.cst python ps_rod.py run <pid> <tag> <m,...>")
