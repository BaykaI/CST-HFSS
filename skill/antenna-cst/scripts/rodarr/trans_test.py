"""Single transition test: channel guide 10x5 (eps 2.55) -> E-plane height taper -> stepped closed
dielectric-filled guides (width a_k, eps_k, length L_k) -> square ferrite guide s x s (port 2).
usage: python trans_test.py <pid> <tag> '<json overrides>'"""
import sys, json, math
from cstlib import *
from geom import params_vba, mat_dielectric, brick
from ps_mrod import pec_wedge

pid, tag = int(sys.argv[1]), sys.argv[2]
P = {"a": 10.0, "b": 5.0, "eps_w": 2.55, "s": 3.2, "bs": 3.2, "Lin": 4.0, "Lh": 8.0,
     "a1": 6.4, "e1": 5.0, "L1": 3.45, "a2": 4.4, "e2": 9.0, "L2": 2.9, "Lr": 6.0, "eps_f": 15.0}
P.update(json.loads(sys.argv[3]) if len(sys.argv) > 3 else {})
PRJ = os.path.join(ROOT, "TRANS_test.cst")
de = cst.interface.DesignEnvironment.connect(pid)
for p in de.list_open_projects():
    pr = de.get_open_project(p); pr.save(); pr.close()
prj = de.new_mws()
h = Hist(prj)
h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
h.add("params", params_vba(P))
h.add("mats", mat_dielectric("fill", "eps_w") + mat_dielectric("d1", "e1", 0.0003) +
      mat_dielectric("d2", "e2", 0.0003) + mat_dielectric("ferdiel", "eps_f", 0.0003))
Z = ["Lin", "Lin+Lh", "Lin+Lh+L1", "Lin+Lh+L1+L2", "Lin+Lh+L1+L2+Lr"]
ZE = Z[4]
s = brick("wg", "t", "fill", "-a/2", "a/2", "-b/2", "b/2", "0", ZE)
s += pec_wedge("wT", True, Z[0], Z[1], True).replace('"ps"', '"t"') + pec_wedge("wB", False, Z[0], Z[1], True).replace('"ps"', '"t"')
s += brick("pT", "t", "PEC", "-a/2", "a/2", "s/2", "b/2", Z[1], ZE) + brick("pB", "t", "PEC", "-a/2", "a/2", "-b/2", "-s/2", Z[1], ZE)
for k, (w, m, z1, z2) in enumerate([("a1", "d1", Z[1], Z[2]), ("a2", "d2", Z[2], Z[3]), ("s", "ferdiel", Z[3], Z[4])], 1):
    s += brick(f"c{k}", "t", m, f"-{w}/2", f"{w}/2", "-s/2", "s/2", z1, z2)
    s += brick(f"wl{k}", "t", "PEC", "-a/2", f"-{w}/2", "-s/2", "s/2", z1, z2)
    s += brick(f"wr{k}", "t", "PEC", f"{w}/2", "a/2", "-s/2", "s/2", z1, z2)
h.add("structure", s + "".join(f'\nSolid.Insert "t:wg", "t:{n}"' for n in
                               ("wT", "wB", "pT", "pB", "c1", "wl1", "wr1", "c2", "wl2", "wr2", "c3", "wl3", "wr3")))
h.add("bc", 'With Boundary\n.Xmin "electric"\n.Xmax "electric"\n.Ymin "electric"\n.Ymax "electric"\n'
            '.Zmin "electric"\n.Zmax "electric"\nEnd With')
h.add("p1", f'''
With Port
 .Reset
 .PortNumber "1"
 .NumberOfModes "1"
 .Coordinates "Full"
 .Orientation "zmin"
 .PortOnBound "True"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "0", "0"
 .Create
End With
With Port
 .Reset
 .PortNumber "2"
 .NumberOfModes "2"
 .AdjustPolarization "True"
 .PolarizationAngle "0"
 .Coordinates "Free"
 .Orientation "zmax"
 .PortOnBound "True"
 .Xrange "-s/2", "s/2"
 .Yrange "-s/2", "s/2"
 .Zrange "{ZE}", "{ZE}"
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
 .StimulationMode "1"
End With''')
prj.save(PRJ, allow_overwrite=True, include_results=False)
prj.model3d.run_solver()
f, y = read_1d(PRJ, "1D Results\\S-Parameters\\S1(1),1(1)")
b = [abs(z) for x, z in zip(f, y) if 13.585 <= x <= 15.015]
res = {"par": P, "f": f, "s11": [[z.real, z.imag] for z in y]}
json.dump(res, open(os.path.join(ROOT, "results", f"trans_{tag}.json"), "w"))
print(f"{tag}: S11max(band) = {20*math.log10(max(b)):.1f} dB   " +
      " ".join(f"{x:.2f}:{20*math.log10(abs(z)):.0f}" for x, z in list(zip(f, y))[::60]), flush=True)
