"""Stage 4: cross-shaped (and reference) planar arrays of rod radiators for 2-D scanning.
Radiator part is solved full-wave (TD, every port excited separately -> full S-matrix + complex
embedded element patterns); the latching ferrite phase shifters are cascaded afterwards as 2-ports
taken from the full-wave phase-shifter model (see cascade.py).

usage: python array_cross.py build <shape> <de_pid>
       python array_cross.py run   <shape> <de_pid> <first_port> <last_port> [suffix]
       python array_cross.py export <shape> <de_pid> <first_port> <last_port> [suffix]
shapes: cross2 (8x8 grid, 2-row arms, 28 el), cross4 (4-row arms, 48 el), full (64 el), row8 (1x8)
"""
import sys, json, math
from cstlib import *
from geom import brick, mat_dielectric, params_vba, eflare_vba, iris_vba, PARAMS

FREQS = (13.6, 14.3, 15.0)


def layout(shape):
    if shape == "row8":
        return 8, 1, [(ix, 0) for ix in range(8)]
    if shape == "tcross4":            # triangular lattice: rows shifted by +-dx/4 alternately
        cells = [(ix, iy) for iy in range(8) for ix in range(8) if 2 <= iy <= 5 or 2 <= ix <= 5]
        return 8, 8, cells
    nx = ny = 8
    arm = {"cross2": (3, 4), "cross4": (2, 5), "full": (0, 7)}[shape]
    cells = [(ix, iy) for iy in range(ny) for ix in range(nx)
             if arm[0] <= ix <= arm[1] or arm[0] <= iy <= arm[1]]
    return nx, ny, cells


def prj_path(shape, suffix=""):
    return os.path.join(ROOT, f"CROSS_{shape}{suffix}.cst")


def row_shift(shape, iy):
    """x-offset of row iy (in units of dx) for triangular lattices."""
    return (0.25 if iy % 2 else -0.25) if shape.startswith("t") else 0.0


def elem_par(shape="cross2"):
    if shape.startswith("t"):
        e = json.load(open(os.path.join(ROOT, "results", "elem_tri_final.json")))
        e.setdefault("Gx", 20.0); e.setdefault("Gy", 20.0)
        return e
    if shape == "row8":   # validation case: exactly the element of the full-wave 1x8 array with ferrites
        e = json.load(open(os.path.join(ROOT, "results", "rod_final.json")))
        e.update({"dx": 12.0, "dy": 12.0, "Gx": 20.0, "Gy": 24.0})
        return e
    e = json.load(open(os.path.join(ROOT, "results", "elem2d_final.json")))
    e.setdefault("Gx", 20.0); e.setdefault("Gy", 20.0)
    return e


def build(de, shape, suffix=""):
    nx, ny, cells = layout(shape)
    rod = elem_par(shape)
    prj = de.new_mws()
    h = Hist(prj)
    h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    p = {"a": PARAMS["a"], "b": PARAMS["b"], "eps_w": PARAMS["eps_w"], "Nx": nx, "Ny": ny,
         "Lw": 16.0, "gt": 2.0}
    p.update(rod)
    h.add("params", params_vba(p))
    h.add("materials", mat_dielectric("fill", "eps_w", 0.0005, (0.8, 0.9, 1.0)) +
          mat_dielectric("rod", "eps_r", 0.0005, (0.3, 0.6, 1.0)))
    # metal body: full rectangular footprint + ground flange margin G
    h.add("body", brick("housing", "body", "PEC", "-Nx*dx/2", "Nx*dx/2", "-Ny*dy/2", "Ny*dy/2", "-Lw", "-gt") +
          brick("flange", "body", "PEC", "-Nx*dx/2-Gx", "Nx*dx/2+Gx", "-Ny*dy/2-Gy", "Ny*dy/2+Gy", "-gt", "0") +
          (brick("hx1", "body", "PEC", "-Nx*dx/2-dx/4", "-Nx*dx/2", "-Ny*dy/2", "Ny*dy/2", "-Lw", "-gt") +
           brick("hx2", "body", "PEC", "Nx*dx/2", "Nx*dx/2+dx/4", "-Ny*dy/2", "Ny*dy/2", "-Lw", "-gt") +
           '\nSolid.Add "body:housing", "body:hx1"\nSolid.Add "body:housing", "body:hx2"'
           if shape.startswith("t") else "") +
          '\nSolid.Add "body:housing", "body:flange"')
    for n, (ix, iy) in enumerate(cells, start=1):
        xc, yc = f"({ix}-(Nx-1)/2+({row_shift(shape, iy)}))*dx", f"({iy}-(Ny-1)/2)*dy"
        s = brick(f"wg{n}", f"el{n}", "fill", f"{xc}-a/2", f"{xc}+a/2", f"{yc}-b/2", f"{yc}+b/2", "-Lw", "-Lfl")
        s += eflare_vba(f"fl{n}", f"el{n}", "fill", xc, yc, "0")
        s += f'\nSolid.Insert "body:housing", "el{n}:wg{n}"\nSolid.Insert "body:housing", "el{n}:fl{n}"'
        s += iris_vba(f"el{n}", str(n), xc, f"el{n}:wg{n}", yc=yc)
        if rod.get("hi2", 0) > 0:
            s += iris_vba(f"el{n}", str(n), xc, f"el{n}:wg{n}", "hi2", "zi2", "irisb", yc=yc)
        s += f'''
With Cylinder
 .Reset
 .Name "rodc{n}"
 .Component "el{n}"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "{xc}"
 .Ycenter "{yc}"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt{n}"
 .Component "el{n}"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "{xc}"
 .Ycenter "{yc}"
 .Segments "0"
 .Create
End With
Solid.Add "el{n}:rodc{n}", "el{n}:rodt{n}"
With Port
 .Reset
 .PortNumber "{n}"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "{xc}-a/2", "{xc}+a/2"
 .Yrange "{yc}-b/2", "{yc}+b/2"
 .Zrange "-Lw", "-Lw"
 .Create
End With'''
        h.add(f"element {n}", s)
    h.add("boundaries", '''
With Boundary
 .Xmin "expanded open"
 .Xmax "expanded open"
 .Ymin "expanded open"
 .Ymax "expanded open"
 .Zmin "open"
 .Zmax "expanded open"
End With''')
    mon = "".join(f'''
With Monitor
 .Reset
 .Name "farfield (f={f})"
 .Domain "Frequency"
 .FieldType "Farfield"
 .MonitorValue "{f}"
 .ExportFarfieldSource "False"
 .UseSubvolume "False"
 .Create
End With''' for f in FREQS)
    h.add("farfield monitors", mon)
    h.add("solver", '''
Solver.FrequencyRange "13.0", "15.6"
ChangeSolverType "HF Time Domain"
With MeshSettings
 .SetMeshType "Hex"
 .Set "Version", 1%
 .Set "StepsPerWaveNear", "16"
 .Set "StepsPerWaveFar", "16"
 .Set "StepsPerBoxNear", "10"
 .Set "StepsPerBoxFar", "1"
End With
With Solver
 .Method "Hexahedral"
 .SteadyStateLimit "-40"
 .AutoNormImpedance "False"
 .StimulationPort "Selected"
 .ResetExcitationModes
 .SimultaneousExcitation "False"
End With''')
    prj.save(prj_path(shape, suffix), allow_overwrite=True, include_results=False)
    return prj, cells


def open_in(pid, path):
    de = cst.interface.DesignEnvironment.connect(pid)
    for p in de.list_open_projects():
        if os.path.normcase(p) == os.path.normcase(path):
            return de, de.get_open_project(p)
    for p in de.list_open_projects():
        pr = de.get_open_project(p)
        while pr.model3d.is_solver_running():
            time.sleep(5)
        pr.save(); pr.close()
    return de, de.open_project(path)


def export_port(prj, path, shape, port, nports, suffix, dth=2.0, dph=3.0):
    """Column `port` of the S-matrix + complex E-theta/E-phi (r=1 m) of the embedded pattern."""
    col = {}
    for i in range(1, nports + 1):
        f, y = read_1d(path, f"1D Results\\S-Parameters\\S{i},{port}")
        col[str(i)] = [[z.real, z.imag] for z in y]
    out = {"f": f, "S": col, "ff": {}}
    for fr in FREQS:
        ff = f"farfield (f={fr}) [{port}]"
        tmp = os.path.join(ROOT, "results", "ffe", f"{shape}_{port}_{fr}.txt")
        os.makedirs(os.path.dirname(tmp), exist_ok=True)
        body = f'''
Dim th As Double, ph As Double, i As Long
Dim a1 As Variant, p1 As Variant, a2 As Variant, p2 As Variant, rg As Variant
SelectTreeItem "Farfields\\{ff}"
FarfieldPlot.Reset
FarfieldPlot.SetPlotMode "Efield"
FarfieldPlot.SetScaleLinear "True"
For th = 0 To 180 Step {dth}
  For ph = 0 To {360 - dph} Step {dph}
    FarfieldPlot.AddListEvaluationPoint th, ph, 0, "spherical", "frequency", "-1"
  Next ph
Next th
FarfieldPlot.CalculateList ""
a1 = FarfieldPlot.GetList("Spherical linear theta abs")
p1 = FarfieldPlot.GetList("Spherical linear theta phase")
a2 = FarfieldPlot.GetList("Spherical linear phi abs")
p2 = FarfieldPlot.GetList("Spherical linear phi phase")
Open "{tmp}" For Output As #2
For i = LBound(a1) To UBound(a1)
  Print #2, CStr(a1(i)) & " " & CStr(p1(i)) & " " & CStr(a2(i)) & " " & CStr(p2(i))
Next i
Close #2
FarfieldPlot.Reset
FarfieldPlot.SetPlotMode "Realized Gain"
FarfieldPlot.AddListEvaluationPoint 0, 0, 0, "spherical", "frequency", "-1"
FarfieldPlot.CalculateList ""
rg = FarfieldPlot.GetList("Spherical abs")
res = CStr(rg(0))'''
        rg0 = float(vba_eval(prj, body).replace(",", "."))
        out["ff"][str(fr)] = {"file": tmp, "rg_dBi_at_0": rg0}
    out.update({"dth": dth, "dph": dph})
    json.dump(out, open(os.path.join(ROOT, "results", "ffe", f"{shape}_port{port}.json"), "w"))


if __name__ == "__main__":
    mode, shape, pid = sys.argv[1], sys.argv[2], int(sys.argv[3])
    suffix = sys.argv[6] if len(sys.argv) > 6 else ""
    path = prj_path(shape, suffix)
    if mode == "build":
        de = cst.interface.DesignEnvironment.connect(pid)
        for p in de.list_open_projects():
            pr = de.get_open_project(p)
            while pr.model3d.is_solver_running():
                time.sleep(5)
            pr.save(); pr.close()
        if os.path.exists(path):
            os.remove(path)
        prj, cells = build(de, shape, suffix)
        ep = elem_par(shape); nx, ny = layout(shape)[:2]
        xy = [((ix - (nx - 1) / 2 + row_shift(shape, iy)) * ep["dx"], (iy - (ny - 1) / 2) * ep["dy"]) for ix, iy in cells]
        json.dump({"cells": cells, "dx": ep["dx"], "dy": ep["dy"], "layout": [nx, ny], "xy": xy},
                  open(os.path.join(ROOT, "results", f"layout_{shape}.json"), "w"))
        print("built", path, len(cells), "elements", bbox(prj, "body:housing"), flush=True)
        sys.exit()
    p1, p2 = int(sys.argv[4]), int(sys.argv[5])
    de, prj = open_in(pid, path)
    nports = len(layout(shape)[2])
    if mode == "run":
        exc = "".join(f'\n .ExcitationPortMode "{i}", "1", "1.0", "0.0", "default", "True"' for i in range(p1, p2 + 1))
        prj.model3d.add_to_history(f"excite ports {p1}-{p2}", f'''With Solver
 .StimulationPort "Selected"
 .ResetExcitationModes
 .SimultaneousExcitation "False"{exc}
End With''')
        t0 = time.time()
        prj.model3d.run_solver()
        print(f"solved ports {p1}-{p2} in {time.time()-t0:.0f} s", flush=True)
        prj.model3d.Save()
    for port in range(p1, p2 + 1):
        export_port(prj, path, shape, port, nports, suffix)
        print("exported port", port, flush=True)
