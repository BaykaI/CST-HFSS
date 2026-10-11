"""Dual-mode (Faraday / Boyd type) latching phase shifter on a METALLIZED SQUARE FERRITE ROD with external
magnetic yokes (скобы) that close the longitudinal flux of the rod (remanent state M = m*Mr along z).

The square rod (s x s, eps 15, plated walls) carries two degenerate polarizations. A reciprocal circular
polarizer at each end (diagonal low-eps slot, quarter-wave) turns the linear TE10 (E || y) into a circular
wave; in the magnetized part the circular wave sees mu +- kappa, i.e. a phase shift FIRST order in M
(odd in m, m in [-1, 1]); the output polarizer (other diagonal) restores E || y.

Layout along z (ports: channel waveguide 10 x 5 mm, eps 2.55):
 Lin | height taper 5->s (Lh) | tr1 | tr2 | polA (Lq, +45 deg slot) | rod (Lf, magnetized) | polB (Lq, -45) | tr2 | tr1 | taper | Lin
usage: python ps_dual.py build <pid>; run with: PS_PRJ=PS_dual_yoke.cst python ps_rod.py run <pid> <tag> <m,...>"""
import sys, json
from cstlib import *
from geom import params_vba, mat_dielectric, mat_ferrite, brick, plate_vba, prism_xz, PARAMS
from ps_mrod import pec_wedge

PRJ = os.path.join(ROOT, os.environ.get("PS_PRJ", "PS_dual_yoke.cst"))
PAR = {
    "a": PARAMS["a"], "b": PARAMS["b"], "eps_w": PARAMS["eps_w"],
    "s": 3.2, "Lh": 6.0,
    "a1": 6.4, "e1": 4.4, "L1": 4.45, "a2": 4.4, "e2": 9.0, "L2": 2.9,   # stepped closed-guide transformer
    "Lcw": 8.0,     # ferrite core wedge (width 0 -> s) in the open reduced-height guide
    "Lwt": 10.0,    # side walls converge from a to s around the core (adiabatic closing)
    "Lq": 23.0, "Lt": 7.0, "ts": 0.2, "eps_s": 40.0,
    "Lf": 35.0, "Lin": 5.0,
    "eps_f": 15.0, "gL": 2.0, "M4pi": 2200.0, "dHf": 20.0, "Hin": 1.0,
    "mlev": 1.0, "msign": 1.0,
}
ZS = ["Lin", "Lin+Lh", "Lin+Lh+Lcw", "Lin+Lh+Lcw+Lwt", "Lin+Lh+Lcw+Lwt+Lq", "Lin+Lh+Lcw+Lwt+Lq+Lf",
      "Lin+Lh+Lcw+Lwt+2*Lq+Lf", "Lin+Lh+Lcw+2*Lwt+2*Lq+Lf", "Lin+Lh+2*(Lcw+Lwt+Lq)+Lf",
      "Lin+2*Lh+2*(Lcw+Lwt+Lq)+Lf"]
ZE = "2*(Lin+Lh+Lcw+Lwt+Lq)+Lf"


def slot(name, z1, z2, angle):
    """Thin low-eps slot along a diagonal of the square rod (rotated by `angle` deg), clipped to the rod."""
    return (plate_vba(name, "ps", z1, z2) + f'''
With Transform
 .Reset
 .Name "ps:{name}"
 .Origin "Free"
 .Center "0", "0", "0"
 .Angle "0", "0", "{angle}"
 .MultipleObjects "False"
 .GroupObjects "False"
 .Repetitions "1"
 .MultipleSelection "False"
 .Transform "Shape", "Rotate"
End With''' + brick(f"{name}clip", "ps", "slotmat", "-s/2", "s/2", "-s/2", "s/2", z1, z2) +
            f'\nSolid.Intersect "ps:{name}", "ps:{name}clip"')


def finish(prj, h, ZEND):
    h.add("boundaries", '''
With Boundary
 .Xmin "electric"
 .Xmax "electric"
 .Ymin "electric"
 .Ymax "electric"
 .Zmin "electric"
 .Zmax "electric"
End With''')
    for n, (o, z) in enumerate([("zmin", "0"), ("zmax", ZEND)], start=1):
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


ZT = ["Lin", "Lin+Lh", "Lin+Lh+L1", "Lin+Lh+L1+L2", "Lin+Lh+L1+L2+Lq", "Lin+Lh+L1+L2+Lq+Lf",
      "Lin+Lh+L1+L2+2*Lq+Lf", "Lin+Lh+L1+2*L2+2*Lq+Lf", "Lin+Lh+2*(L1+L2+Lq)+Lf",
      "Lin+2*Lh+2*(L1+L2+Lq)+Lf"]
ZTE = "2*(Lin+Lh+L1+L2+Lq)+Lf"


def build_step(de):
    """Same device, but the channel -> rod transitions are stepped closed dielectric-filled guides
    (a1 x s, e1, L1) and (a2 x s, e2, L2) — optimized separately with trans_opt.py."""
    prj = de.new_mws()
    h = Hist(prj)
    h.add("units", 'With Units' + chr(10) + '.Geometry "mm"' + chr(10) + '.Frequency "GHz"' + chr(10) + '.Time "ns"' + chr(10) + 'End With')
    h.add("params", params_vba(PAR) + chr(10) + 'MakeSureParameterExists "bs", "s"' + chr(10) + 'MakeSureParameterExists "wf", "s"')
    h.add("materials", mat_dielectric("fill", "eps_w", 0.0005, (0.8, 0.9, 1.0)) +
          mat_dielectric("d1", "e1", 0.0003) + mat_dielectric("d2", "e2", 0.0003) +
          mat_dielectric("ferdiel", "eps_f", 0.0003, (0.5, 0.35, 0.35)) +
          mat_dielectric("slotmat", "eps_s", 0.0003, (0.95, 0.95, 0.95)) +
          mat_ferrite("ferz1", "mlev*M4pi", "0", "0", "msign*Hin"))
    Z = ZT
    h.add("guide", brick("wg", "ps", "fill", "-a/2", "a/2", "-b/2", "b/2", "0", ZTE))
    st = pec_wedge("wT1", True, Z[0], Z[1], True) + pec_wedge("wB1", False, Z[0], Z[1], True)
    st += pec_wedge("wT2", True, Z[9], Z[8], False) + pec_wedge("wB2", False, Z[9], Z[8], False)
    st += brick("pT", "ps", "PEC", "-a/2", "a/2", "s/2", "b/2", Z[1], Z[8])
    st += brick("pB", "ps", "PEC", "-a/2", "a/2", "-b/2", "-s/2", Z[1], Z[8])
    names = ["wT1", "wB1", "wT2", "wB2", "pT", "pB"]
    for tag, (w, m, z1, z2) in {"1a": ("a1", "d1", Z[1], Z[2]), "2a": ("a2", "d2", Z[2], Z[3]),
                                "2b": ("a2", "d2", Z[6], Z[7]), "1b": ("a1", "d1", Z[7], Z[8])}.items():
        st += brick(f"c{tag}", "ps", m, f"-{w}/2", f"{w}/2", "-s/2", "s/2", z1, z2)
        st += brick(f"l{tag}", "ps", "PEC", "-a/2", f"-{w}/2", "-s/2", "s/2", z1, z2)
        st += brick(f"r{tag}", "ps", "PEC", f"{w}/2", "a/2", "-s/2", "s/2", z1, z2)
        names += [f"c{tag}", f"l{tag}", f"r{tag}"]
    st += brick("polA", "ps", "ferdiel", "-s/2", "s/2", "-s/2", "s/2", Z[3], Z[4])
    st += brick("rod", "ps", "ferz1", "-s/2", "s/2", "-s/2", "s/2", Z[4], Z[5])
    st += brick("polB", "ps", "ferdiel", "-s/2", "s/2", "-s/2", "s/2", Z[5], Z[6])
    st += brick("sL", "ps", "PEC", "-a/2", "-s/2", "-s/2", "s/2", Z[3], Z[6])
    st += brick("sR", "ps", "PEC", "s/2", "a/2", "-s/2", "s/2", Z[3], Z[6])
    h.add("structure", st)
    h.add("polarizer plates", slot("slA", Z[3], Z[4], 45) + slot("slB", Z[5], Z[6], -45) +
          chr(10) + 'Solid.Insert "ps:polA", "ps:slA"' + chr(10) + 'Solid.Insert "ps:polB", "ps:slB"')
    names += ["polA", "slA", "rod", "polB", "slB", "sL", "sR"]
    h.add("insert", "".join(chr(10) + f'Solid.Insert "ps:wg", "ps:{n}"' for n in names))
    finish(prj, h, ZTE)
    return prj


def build(de):
    prj = de.new_mws()
    h = Hist(prj)
    h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    h.add("params", params_vba(PAR) + '\nMakeSureParameterExists "bs", "s"\nMakeSureParameterExists "wf", "s"')
    h.add("materials", mat_dielectric("fill", "eps_w", 0.0005, (0.8, 0.9, 1.0)) +
          mat_dielectric("ferdiel", "eps_f", 0.0003, (0.5, 0.35, 0.35)) +
          mat_dielectric("slotmat", "eps_s", 0.0, (0.95, 0.95, 0.95)) +
          mat_ferrite("ferz1", "mlev*M4pi", "0", "0", "msign*Hin"))
    P = dict(PAR)
    Z = ZS
    h.add("guide", brick("wg", "ps", "fill", "-a/2", "a/2", "-b/2", "b/2", "0", ZE))
    st = pec_wedge("wT1", True, Z[0], Z[1], True) + pec_wedge("wB1", False, Z[0], Z[1], True)
    st += pec_wedge("wT2", True, Z[9], Z[8], False) + pec_wedge("wB2", False, Z[9], Z[8], False)
    st += brick("pT", "ps", "PEC", "-a/2", "a/2", "s/2", "b/2", Z[1], Z[8])
    st += brick("pB", "ps", "PEC", "-a/2", "a/2", "-b/2", "-s/2", Z[1], Z[8])
    # ferrite core: wedge tips, constant-width core under the converging walls
    st += prism_xz("cwA", "ps", "ferdiel", [("0", Z[1]), ("s/2", Z[2]), ("-s/2", Z[2])], "-s/2", "s", P)
    st += brick("coreA", "ps", "ferdiel", "-s/2", "s/2", "-s/2", "s/2", Z[2], Z[3])
    st += brick("coreB", "ps", "ferdiel", "-s/2", "s/2", "-s/2", "s/2", Z[6], Z[7])
    st += prism_xz("cwB", "ps", "ferdiel", [("0", Z[8]), ("s/2", Z[7]), ("-s/2", Z[7])], "-s/2", "s", P)
    # converging side walls (PEC triangles) and the plated rod walls
    st += prism_xz("swRA", "ps", "PEC", [("a/2", Z[2]), ("a/2", Z[3]), ("s/2", Z[3])], "-s/2", "s", P)
    st += prism_xz("swLA", "ps", "PEC", [("-a/2", Z[2]), ("-a/2", Z[3]), ("-s/2", Z[3])], "-s/2", "s", P)
    st += prism_xz("swRB", "ps", "PEC", [("a/2", Z[7]), ("a/2", Z[6]), ("s/2", Z[6])], "-s/2", "s", P)
    st += prism_xz("swLB", "ps", "PEC", [("-a/2", Z[7]), ("-a/2", Z[6]), ("-s/2", Z[6])], "-s/2", "s", P)
    st += brick("polA", "ps", "ferdiel", "-s/2", "s/2", "-s/2", "s/2", Z[3], Z[4])
    st += brick("rod", "ps", "ferz1", "-s/2", "s/2", "-s/2", "s/2", Z[4], Z[5])
    st += brick("polB", "ps", "ferdiel", "-s/2", "s/2", "-s/2", "s/2", Z[5], Z[6])
    st += brick("sL", "ps", "PEC", "-a/2", "-s/2", "-s/2", "s/2", Z[3], Z[6])
    st += brick("sR", "ps", "PEC", "s/2", "a/2", "-s/2", "s/2", Z[3], Z[6])
    h.add("structure", st)
    h.add("polarizer plates", slot("slA", Z[3], Z[4], 45) + slot("slB", Z[5], Z[6], -45) +
          '\nSolid.Insert "ps:polA", "ps:slA"\nSolid.Insert "ps:polB", "ps:slB"')
    h.add("insert", "".join(f'\nSolid.Insert "ps:wg", "ps:{n}"' for n in
                            ("wT1", "wB1", "wT2", "wB2", "pT", "pB", "cwA", "coreA", "coreB", "cwB",
                             "swRA", "swLA", "swRB", "swLB", "polA", "slA", "rod", "polB", "slB", "sL", "sR")))
    finish(prj, h, ZE)
    return prj


if __name__ == "__main__":
    pid = int(sys.argv[2])
    de = cst.interface.DesignEnvironment.connect(pid)
    for p in de.list_open_projects():
        pr = de.get_open_project(p)
        while pr.model3d.is_solver_running():
            time.sleep(5)
        pr.save(); pr.close()
    prj = build_step(de) if os.environ.get("TRANS", "step") == "step" else build(de)
    print("built", [(n, bbox(prj, n)) for n in ("ps:rod", "ps:c1a", "ps:c2a", "ps:l2b", "ps:polA", "ps:sL")])
