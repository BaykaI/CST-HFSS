"""Stage 1: single-channel latching twin-toroid ferrite phase shifter (CST MWS, TD solver).
Sweeps the remanent magnetization level m = M/Mr in [-1, 1] and stores S11/S21 vs frequency.
usage: python ps_build.py [build|run] [m1,m2,...]
"""
import sys, json, cmath, math
from cstlib import *
from geom import *

PRJ = os.path.join(ROOT, "PS_twin_toroid.cst")
LIN = 6.0  # feed waveguide length each side


def build(de):
    prj = de.new_mws()
    h = Hist(prj)
    h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    p = dict(PARAMS)
    p.update({"mlev": 1.0, "msign": 1.0, "Lin": LIN})
    h.add("params", params_vba(p))
    h.add("materials",
          mat_dielectric("fill", "eps_w", 0.0005, (0.8, 0.9, 1.0)) +
          mat_dielectric("win", "eps_c", 0.0003, (0.9, 0.9, 0.5)) +
          mat_dielectric("tr1", "eps_t1", 0.0003, (0.6, 0.6, 0.9)) +
          mat_dielectric("tr2", "eps_t2", 0.0003, (0.4, 0.4, 0.8)) +
          ferrite_set("1", "mlev*M4pi", "msign"))
    h.add("waveguide fill", brick("wg", "ps", "fill", "-a/2", "a/2", "-b/2", "b/2", "0", "2*Lin+"+ps_length()))
    h.add("phase shifter", phase_shifter_vba("ps", "1", "0", "0", "Lin"))
    h.add("insert", insert_all("ps", "wg", [f"ps:{n}1" for n in PS_PARTS]))
    h.add("boundaries", '''
With Boundary
 .Xmin "electric"
 .Xmax "electric"
 .Ymin "electric"
 .Ymax "electric"
 .Zmin "electric"
 .Zmax "electric"
End With''')
    for n, (o, z) in enumerate([("zmin", "0"), ("zmax", "2*Lin+"+ps_length())], start=1):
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


def sparams(prj_path, run_id=None):
    return {s: read_1d(prj_path, f"1D Results\S-Parameters\{s}", run_id) for s in ("S1,1", "S2,1")}


def open_or_build():
    de = get_de()
    for pth in de.list_open_projects():
        if os.path.normcase(pth) == os.path.normcase(PRJ):
            return de, de.get_open_project(pth) if hasattr(de, "get_open_project") else de.active_project()
    if os.path.exists(PRJ):
        return de, de.open_project(PRJ)
    return de, build(de)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "run"
    de = get_de()
    if mode == "build":
        build(de)
        print("built", PRJ)
        sys.exit()
    de, prj = open_or_build()
    for k, v in json.loads(os.environ.get("PS_SET", "{}")).items():
        prj.model3d.StoreParameter(k, v)
    levels = [float(v) for v in sys.argv[2].split(",")] if len(sys.argv) > 2 else [1.0, -1.0]
    res = {}
    for m in levels:
        prj.model3d.StoreParameter("mlev", abs(m) if abs(m) > 1e-3 else 1e-3)
        prj.model3d.StoreParameter("msign", 1.0 if m >= 0 else -1.0)
        prj.model3d.full_history_rebuild()
        t0 = time.time()
        prj.model3d.run_solver()
        sp = sparams(PRJ)
        f, s21 = sp["S2,1"]
        _, s11 = sp["S1,1"]
        res[m] = {"f": f, "s21": [[z.real, z.imag] for z in s21], "s11": [[z.real, z.imag] for z in s11]}
        i0 = min(range(len(f)), key=lambda i: abs(f[i] - 14.3))
        print(f"m={m:+.2f}  {time.time()-t0:5.0f}s  |S21|={20*math.log10(abs(s21[i0])):.2f} dB  "
              f"ang={math.degrees(cmath.phase(s21[i0])):8.2f}  |S11|={20*math.log10(abs(s11[i0])):.1f} dB", flush=True)
        tag = sys.argv[3] if len(sys.argv) > 3 else "ps_sweep"
        with open(os.path.join(ROOT, "results", tag + ".json"), "w") as fo:
            json.dump(res, fo)
    prj.model3d.Save()
