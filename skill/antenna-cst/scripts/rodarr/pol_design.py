"""Quarter-wave polarizer design for the dual-mode rod phase shifter.
Square ferrite waveguide s x s (eps 15, PEC walls = boundaries) with a diagonal high-eps plate of length Lq.
Two-mode ports with polarization aligned to the diagonals (+45 / -45 deg) give the phases of the two
eigen-polarizations -> differential phase per mm -> Lq for 90 deg.
usage: python pol_design.py <pid> <Lq> [ts eps_s]"""
import sys, json, math, cmath
from cstlib import *
from geom import params_vba, mat_dielectric, brick

pid, Lq = int(sys.argv[1]), float(sys.argv[2])
Lt = float(os.environ.get("LT", "0"))
ts = float(sys.argv[3]) if len(sys.argv) > 3 else 0.3
eps_s = float(sys.argv[4]) if len(sys.argv) > 4 else 40.0
PRJ = os.path.join(ROOT, "POL_design.cst")


def plate_vba(name, comp, z1, z2):
    """Plate in the x-z plane (width s*sqrt2, thickness ts along y) with pointed ends of length Lt,
    to be rotated about z afterwards. Hexagon extruded along +y from y=-ts/2."""
    w = "s*0.7071068"
    pts = [("0", z1), (w, f"({z1})+Lt"), (w, f"({z2})-Lt"), ("0", z2), (f"-{w}", f"({z2})-Lt"), (f"-{w}", f"({z1})+Lt")]
    s = f'''
With Polygon3D
 .Reset
 .Name "{name}_p"
 .Curve "{name}_c"'''
    pts = pts[::-1]            # (P1-P0)x(P2-P0) along +y for L > 2*Lt -> extrusion -ts/2 .. +ts/2
    for x, z in pts + [pts[0]]:
        s += f'\n .Point "{x}", "-ts/2", "{z}"'
    s += f'''
 .Create
End With
With ExtrudeCurve
 .Reset
 .Name "{name}"
 .Component "{comp}"
 .Material "slotmat"
 .Thickness "ts"
 .Twistangle "0.0"
 .Taperangle "0.0"
 .DeleteProfile "True"
 .Curve "{name}_c:{name}_p"
 .Create
End With'''
    return s
de = cst.interface.DesignEnvironment.connect(pid)
for p in de.list_open_projects():
    pr = de.get_open_project(p); pr.save(); pr.close()
prj = de.new_mws()
h = Hist(prj)
h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
h.add("params", params_vba({"s": 3.2, "Lq": Lq, "Le": 3.0, "ts": ts, "eps_s": eps_s, "eps_f": 15.0, "Lt": Lt}))
h.add("materials", mat_dielectric("ferdiel", "eps_f", 0.0003) + mat_dielectric("slotmat", "eps_s", 0.0003))
h.add("rod", brick("rod", "p", "ferdiel", "-s/2", "s/2", "-s/2", "s/2", "0", "2*Le+Lq") +
      plate_vba("sl", "p", "Le", "Le+Lq") + '''
With Transform
 .Reset
 .Name "p:sl"
 .Origin "Free"
 .Center "0", "0", "0"
 .Angle "0", "0", "45"
 .MultipleObjects "False"
 .GroupObjects "False"
 .Repetitions "1"
 .MultipleSelection "False"
 .Transform "Shape", "Rotate"
End With''' + brick("clip", "p", "slotmat", "-s/2", "s/2", "-s/2", "s/2", "Le", "Le+Lq") +
      '\nSolid.Intersect "p:sl", "p:clip"\nSolid.Insert "p:rod", "p:sl"')
h.add("bc", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
            '.Zmin "electric"\n.Zmax "electric"\nEnd With')
for n, (o, z) in enumerate([("zmin", "0"), ("zmax", "2*Le+Lq")], start=1):
    h.add(f"port{n}", f'''
With Port
 .Reset
 .PortNumber "{n}"
 .NumberOfModes "2"
 .AdjustPolarization "True"
 .PolarizationAngle "45"
 .ReferencePlaneDistance "0"
 .Coordinates "Full"
 .Orientation "{o}"
 .PortOnBound "True"
 .Xrange "-s/2", "s/2"
 .Yrange "-s/2", "s/2"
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
 .Set "StepsPerBoxNear", "10"
End With
With Solver
 .Method "Hexahedral"
 .SteadyStateLimit "-45"
 .StimulationPort "1"
 .StimulationMode "All"
End With''')
prj.save(PRJ, allow_overwrite=True, include_results=False)
print("plate bbox", bbox(prj, "p:sl"), flush=True)
prj.model3d.run_solver()
out = {}
tree = [t for t in cst.results.ProjectFile(PRJ, allow_interactive=True).get_3d().get_tree_items()
        if t.startswith("1D Results\\S-Parameters\\")]
for t in tree:
    f, y = read_1d(PRJ, t)
    out[t.split("\\")[-1]] = {"f": f, "y": [[z.real, z.imag] for z in y]}
json.dump(out, open(os.path.join(ROOT, "results", f"pol_{Lq}_{ts}_{eps_s}.json"), "w"))
for k in sorted(out):
    f = out[k]["f"]; i = min(range(len(f)), key=lambda j: abs(f[j] - 14.3))
    z = complex(*out[k]["y"][i])
    print(f"{k:14s} |S|={abs(z):.3f}  arg={math.degrees(cmath.phase(z)):8.2f}")
