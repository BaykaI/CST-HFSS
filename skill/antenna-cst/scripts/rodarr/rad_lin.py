"""Rod radiator in an infinite LINEAR array (single row): periodic along x only, open in y and z,
metal housing (dy wide) with a ground flange (+-Gy beyond it) exactly as in the finite 1xN model.
FD solver, periodic boundaries with frequency-dependent phase for scan angle th_s in the x-z plane.
usage: python rad_lin.py build | run <tag> "th1;th2"   (overrides via env RC_SET json)"""
import sys, json, math
from cstlib import *
from geom import brick, mat_dielectric, params_vba, eflare_vba, iris_vba, PARAMS

PRJ = os.path.join(ROOT, "RAD_linear_cell.cst")
TREE = r"1D Results\S-Parameters\S1,1"

RPAR = {
    "a": PARAMS["a"], "b": PARAMS["b"], "eps_w": PARAMS["eps_w"], "dx": 12.0, "dy": 12.0,
    "Lw": 12.0, "gt": 2.0, "Gy": 24.0,
    "eps_r": 2.55, "rb": 5.0, "rt": 2.3, "Lr": 20.0, "Lc": 1.0, "bap": 9.2, "Lfl": 6.0,
    "hi": 1.1, "zi": 11.0, "ti": 0.5,   # capacitive matching diaphragm
    "th_s": 0.0,
    "ph_x": 0.0,   # inter-element phase (deg), constant over frequency like a ferrite phase shifter
}


def build(de):
    prj = de.new_mws()
    h = Hist(prj)
    h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    h.add("params", params_vba(RPAR))
    h.add("materials", mat_dielectric("fill", "eps_w", 0.0005, (0.8, 0.9, 1.0)) +
          mat_dielectric("rod", "eps_r", 0.0005, (0.3, 0.6, 1.0)))
    h.add("housing", brick("housing", "rad", "PEC", "-dx/2", "dx/2", "-dy/2", "dy/2", "-Lw", "-gt") +
          brick("flange", "rad", "PEC", "-dx/2", "dx/2", "-dy/2-Gy", "dy/2+Gy", "-gt", "0") +
          '\nSolid.Add "rad:housing", "rad:flange"')
    h.add("wg", brick("wg", "rad", "fill", "-a/2", "a/2", "-b/2", "b/2", "-Lw", "-Lfl") +
          eflare_vba("fl", "rad", "fill", "0", "0", "0") +
          '\nSolid.Insert "rad:housing", "rad:wg"\nSolid.Insert "rad:housing", "rad:fl"')
    h.add("iris", iris_vba("rad", "", "0", "rad:wg"))
    h.add("rod", '''
With Cylinder
 .Reset
 .Name "rodc"
 .Component "rad"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "0"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt"
 .Component "rad"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "0"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "rad:rodc", "rad:rodt"''')
    h.add("boundaries", '''
With Boundary
 .Xmin "periodic"
 .Xmax "periodic"
 .Ymin "expanded open"
 .Ymax "expanded open"
 .Zmin "open"
 .Zmax "expanded open"
 .Xsymmetry "none"
 .Ysymmetry "none"
 .Zsymmetry "none"
 .XPeriodicShift "ph_x"
 .YPeriodicShift "0.0"
 .ZPeriodicShift "0.0"
 .PeriodicUseConstantAngles "False"
 .SetPeriodicBoundaryAngles "th_s", "0"
 .SetPeriodicBoundaryAnglesDirection "outward"
End With''')
    h.add("port", '''
With Port
 .Reset
 .PortNumber "1"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "-a/2", "a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With''')
    h.add("solver", '''
Solver.FrequencyRange "13.0", "15.6"
ChangeSolverType "HF Frequency Domain"
With FDSolver
 .Reset
 .SetMethod "Tetrahedral", "General purpose"
 .OrderTet "Second"
 .Stimulation "1", "1"
 .MeshAdaptionTet "True"
 .ResetSampleIntervals "all"
 .AddSampleInterval "", "", "1", "Automatic", "True"
 .AddSampleInterval "", "", "", "Automatic", "False"
End With
With MeshAdaption3D
 .SetType "HighFrequencyTet"
 .SetAdaptionStrategy "Energy"
 .MinPasses "6"
 .MaxPasses "15"
 .MaxDeltaS "0.005"
 .ClearStopCriteria
 .AddSParameterStopCriterion "True", "0", "0", "0.005", "2", "True"
End With''')
    prj.save(PRJ, allow_overwrite=True, include_results=False)
    return prj


def s11(match=None):
    return read_1d(PRJ, TREE, match=match)


def summary(f, s, f1=13.585, f2=15.015):
    worst = max(abs(v) for x, v in zip(f, s) if f1 <= x <= f2)
    return worst, (1 + worst) / (1 - worst)


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "build":
        if os.path.exists(PRJ):
            os.remove(PRJ)
        de, prj = de_for(PRJ, builder=build)
        print("built")
        sys.exit()
    tag = sys.argv[2]
    ths = [float(v) for v in (sys.argv[3] if len(sys.argv) > 3 else "0").split(";")]
    de, prj = de_for(PRJ)
    over = json.loads(os.environ.get("RC_SET", "{}"))
    for k, v in over.items():
        prj.model3d.StoreParameter(k, v)
    out = {}
    for th in ths:
        prj.model3d.StoreParameter("th_s", th)
        prj.model3d.StoreParameter("ph_x", 360 * 12.0 / (299.792458 / 14.3) * math.sin(math.radians(th)))
        prj.model3d.full_history_rebuild()
        t0 = time.time()
        prj.model3d.run_solver()
        f, s = s11(match=dict(over, th_s=th, ph_x=360 * 12.0 / (299.792458 / 14.3) * math.sin(math.radians(th))))
        w, vs = summary(f, s)
        out[str(th)] = {"f": f, "s11": [[z.real, z.imag] for z in s]}
        print(f"theta={th:4.1f}  {time.time()-t0:5.0f}s  worst|S11|={20*math.log10(w):6.2f} dB  VSWRmax={vs:.3f}", flush=True)
        with open(os.path.join(ROOT, "results", f"rl_{tag}.json"), "w") as fo:
            json.dump({"par": over, "res": out}, fo)
    prj.model3d.Save()
