"""Stage 2: dielectric rod radiator in an infinite array (unit cell + Floquet port, FD solver).
Active reflection at broadside and at 30 deg scan (H-plane, phi=0 / E-plane, phi=90).
usage: python rad_cell.py build | run <tag> [theta,phi;theta,phi...]    (PARAM overrides via env RC_SET json)
"""
import sys, json, math, cmath
from cstlib import *
from geom import brick, mat_dielectric, params_vba, eflare_vba, iris_vba, PARAMS

PRJ = os.path.join(ROOT, os.environ.get("RC_PRJ", "RAD_unit_cell.cst"))
TRI = os.environ.get("LATTICE", "rect") == "tri"
import math as _m
LAT = [float(v) for v in os.environ.get("RC_LAT", "11.0,9.0").split(",")]      # tri: row pitch d, row spacing dy
DS2 = _m.hypot(LAT[0] / 2, LAT[1]); ANG = _m.degrees(_m.atan2(LAT[1], LAT[0] / 2))

RPAR = {
    "a": PARAMS["a"], "b": PARAMS["b"], "eps_w": PARAMS["eps_w"], "dx": 12.0, "dy": 12.0,
    "Lw": 16.0,            # feed waveguide length below the aperture
    "eps_r": 2.55,         # rod material (same as waveguide filling, Rexolite/polystyrene)
    "rb": 5.0,             # rod base radius
    "rt": 2.3,             # rod tip radius
    "Lr": 20.0,            # tapered rod length
    "Lc": 1.0,             # straight cylindrical section at the rod base
    "bap": 9.2,            # E-plane height of the flared waveguide aperture
    "hi": 0.6, "zi": 11.0, "ti": 0.5,   # capacitive matching diaphragm
    "Lfl": 6.0,            # length of the linear E-plane flare
    "Lair": 12.0,          # air above the rod tip
    "th_s": 0.0, "ph_s": 0.0,
}


def build(de):
    prj = de.new_mws()
    h = Hist(prj)
    h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    P = dict(RPAR)
    if TRI:
        P.update({"dx": LAT[0], "dy": LAT[1], "bap": 8.2, "rb": 4.2, "rt": 2.8, "hi": 0.47, "zi": 10.0})
    h.add("params", params_vba(P))
    h.add("materials", mat_dielectric("fill", "eps_w", 0.0005, (0.8, 0.9, 1.0)) +
          mat_dielectric("rod", "eps_r", 0.0005, (0.3, 0.6, 1.0)))
    h.add("plate", brick("plate", "rad", "PEC", "-dx/2", "dx/2", "-dy/2", "dy/2", "-Lw", "0"))
    h.add("wg", brick("wg", "rad", "fill", "-a/2", "a/2", "-b/2", "b/2", "-Lw", "-Lfl"))
    h.add("flare", eflare_vba("fl", "rad", "fill", "0", "0", "0"))
    h.add("insert wg", 'Solid.Insert "rad:plate", "rad:wg"\nSolid.Insert "rad:plate", "rad:fl"')
    h.add("iris", iris_vba("rad", "", "0", "rad:wg"))
    h.add("rod", f'''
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
    h.add("air box marker", brick("airtop", "air", "Vacuum", "-dx/2", "dx/2", "-dy/2", "dy/2", "Lc+Lr", "Lc+Lr+Lair"))
    h.add("boundaries", '''
With Boundary
 .Xmin "unit cell"
 .Xmax "unit cell"
 .Ymin "unit cell"
 .Ymax "unit cell"
 .Zmin "electric"
 .Zmax "expanded open"
 .Xsymmetry "none"
 .Ysymmetry "none"
 .Zsymmetry "none"
 .XPeriodicShift "0.0"
 .YPeriodicShift "0.0"
 .ZPeriodicShift "0.0"
 .PeriodicUseConstantAngles "False"
 .SetPeriodicBoundaryAngles "th_s", "ph_s"
 .SetPeriodicBoundaryAnglesDirection "outward"
 .UnitCellFitToBoundingBox "{fit}"
 .UnitCellDs1 "{ds1}"
 .UnitCellDs2 "{ds2}"
 .UnitCellAngle "{ang}"
End With
With FloquetPort
 .Reset
 .SetDialogTheta "0"
 .SetDialogPhi "0"
 .SetPolarizationIndependentOfScanAnglePhi "0.0", "False"
 .SetSortCode "+beta/pw"
 .SetCustomizedListFlag "False"
 .Port "Zmax"
 .SetNumberOfModesConsidered "2"
 .SetDistanceToReferencePlane "0.0"
 .SetUseCircularPolarization "False"
End With'''.replace("{fit}", "False" if TRI else "True")
                .replace("{ds1}", "dx" if TRI else "0.0")
                .replace("{ds2}", f"{DS2:.6f}" if TRI else "0.0")
                .replace("{ang}", f"{ANG:.6f}" if TRI else "90.0"))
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


def s11(prj_path, match=None):
    f, s = read_1d(prj_path, r"1D Results\S-Parameters\S1(1),1(1)", match=match)
    return f, s


def open_prj(de):
    for pth in de.list_open_projects():
        if os.path.normcase(pth) == os.path.normcase(PRJ):
            return de.active_project()
    return de.open_project(PRJ)


def summary(f, s, f1=13.585, f2=15.015):
    band = [abs(v) for x, v in zip(f, s) if f1 <= x <= f2]
    worst = max(band)
    vswr = (1 + worst) / (1 - worst)
    return worst, vswr


if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "build":
        if os.path.exists(PRJ):
            os.remove(PRJ)
        de, prj = de_for(PRJ, builder=build)
        print("built")
        sys.exit()
    tag = sys.argv[2]
    scans = [tuple(float(v) for v in t.split(",")) for t in (sys.argv[3] if len(sys.argv) > 3 else "0,0").split(";")]
    de, prj = de_for(PRJ)
    for k, v in json.loads(os.environ.get("RC_SET", "{}")).items():
        prj.model3d.StoreParameter(k, v)
    out = {}
    for th, ph in scans:
        prj.model3d.StoreParameter("th_s", th)
        prj.model3d.StoreParameter("ph_s", ph)
        prj.model3d.full_history_rebuild()
        t0 = time.time()
        prj.model3d.run_solver()
        f, s = s11(PRJ, match=dict(json.loads(os.environ.get("RC_SET", "{}")), th_s=th, ph_s=ph))
        w, vs = summary(f, s)
        out[f"{th},{ph}"] = {"f": f, "s11": [[z.real, z.imag] for z in s]}
        print(f"theta={th:4.1f} phi={ph:4.1f}  {time.time()-t0:5.0f}s  worst|S11|={20*math.log10(w):6.2f} dB  VSWRmax={vs:.3f}",
              flush=True)
        with open(os.path.join(ROOT, "results", f"rc_{tag}.json"), "w") as fo:
            json.dump({"par": json.loads(os.environ.get("RC_SET", "{}")), "res": out}, fo)
    prj.model3d.Save()
