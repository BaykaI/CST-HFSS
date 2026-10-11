"""Stage 3: 1 x N linear array of dielectric rod radiators, each channel fed through its own
latching twin-toroid ferrite phase shifter. All ports are excited simultaneously with EQUAL
amplitude and phase: the beam is steered only by the remanent magnetization state of the ferrites.

usage: python array_build.py build
       python array_build.py run <tag> <m1,m2,...,mN>      (signed levels m = M/Mr)
"""
import sys, json, math
from cstlib import *
from geom import (PARAMS, params_vba, mat_dielectric, ferrite_set, brick, phase_shifter_vba, eflare_vba, iris_vba,
                  PS_PARTS, ps_length)

N = 8
PRJ = os.path.join(ROOT, f"ARRAY_1x{N}_rod_ferritePS{os.environ.get('ARRAY_SUFFIX', '')}.cst")
FREQS = (13.6, 14.3, 15.0)


def rod_par():
    with open(os.path.join(ROOT, "results", "rod_final.json")) as f:
        return json.load(f)


def build(de, rod):
    prj = de.new_mws()
    h = Hist(prj)
    h.add("units", 'With Units\n.Geometry "mm"\n.Frequency "GHz"\n.Time "ns"\nEnd With')
    p = dict(PARAMS)
    p.update({"N": N, "Lin": 6.0, "Gx": 20.0, "Gy": 24.0, "gt": 2.0})
    p.update(rod)
    # plain waveguide between phase shifter and aperture (holds the matching diaphragm)
    p["Lw"] = max(rod["Lfl"] + 4.0, rod.get("zi", 0) + 5.0)
    for i in range(1, N + 1):
        p[f"mlev{i}"] = 1.0
        p[f"msign{i}"] = 1.0
    h.add("params", params_vba(p))
    mats = (mat_dielectric("fill", "eps_w", 0.0005, (0.8, 0.9, 1.0)) +
            mat_dielectric("rod", "eps_r", 0.0005, (0.3, 0.6, 1.0)) +
            mat_dielectric("win", "eps_c", 0.0003, (0.9, 0.9, 0.5)) +
            mat_dielectric("tr1", "eps_t1", 0.0003, (0.6, 0.6, 0.9)) +
            mat_dielectric("tr2", "eps_t2", 0.0003, (0.4, 0.4, 0.8)))
    h.add("materials", mats)
    for i in range(1, N + 1):
        h.add(f"ferrite ch{i}", ferrite_set(str(i), f"mlev{i}*M4pi", f"msign{i}"))
    zp = f"(-Lw-{ps_length()}-Lin)"  # port plane
    # metal housing + ground flange
    h.add("housing", brick("housing", "body", "PEC", "-N*dx/2", "N*dx/2", "-dy/2", "dy/2", zp, "-gt") +
          brick("flange", "body", "PEC", "-N*dx/2-Gx", "N*dx/2+Gx", "-dy/2-Gy", "dy/2+Gy", "-gt", "0"))
    h.add("merge body", 'Solid.Add "body:housing", "body:flange"')
    for i in range(1, N + 1):
        xc = f"({i}-(N+1)/2)*dx"
        s = brick(f"wg{i}", f"ch{i}", "fill", f"{xc}-a/2", f"{xc}+a/2", "-b/2", "b/2", zp, "-Lfl")
        s += eflare_vba(f"fl{i}", f"ch{i}", "fill", xc, "0", "0")
        s += f'\nSolid.Insert "body:housing", "ch{i}:wg{i}"\nSolid.Insert "body:housing", "ch{i}:fl{i}"'
        s += iris_vba(f"ch{i}", str(i), xc, f"ch{i}:wg{i}")
        s += phase_shifter_vba(f"ch{i}", str(i), xc, "0", f"-Lw-{ps_length()}")
        s += "".join(f'\nSolid.Insert "ch{i}:wg{i}", "ch{i}:{n}{i}"' for n in PS_PARTS)
        s += f'''
With Cylinder
 .Reset
 .Name "rodc{i}"
 .Component "ch{i}"
 .Material "rod"
 .OuterRadius "rb"
 .InnerRadius "0.0"
 .Axis "z"
 .Zrange "0", "Lc"
 .Xcenter "{xc}"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
With Cone
 .Reset
 .Name "rodt{i}"
 .Component "ch{i}"
 .Material "rod"
 .BottomRadius "rb"
 .TopRadius "rt"
 .Axis "z"
 .Zrange "Lc", "Lc+Lr"
 .Xcenter "{xc}"
 .Ycenter "0"
 .Segments "0"
 .Create
End With
Solid.Add "ch{i}:rodc{i}", "ch{i}:rodt{i}"'''
        h.add(f"channel {i}", s)
        h.add(f"port {i}", f'''
With Port
 .Reset
 .PortNumber "{i}"
 .NumberOfModes "1"
 .AdjustPolarization "False"
 .PolarizationAngle "0.0"
 .ReferencePlaneDistance "0"
 .Coordinates "Free"
 .Orientation "zmin"
 .PortOnBound "True"
 .ClipPickedPortToBound "False"
 .Xrange "{xc}-a/2", "{xc}+a/2"
 .Yrange "-b/2", "b/2"
 .Zrange "{zp}", "{zp}"
 .Create
End With''')
    h.add("boundaries", '''
With Boundary
 .Xmin "expanded open"
 .Xmax "expanded open"
 .Ymin "expanded open"
 .Ymax "expanded open"
 .Zmin "open"
 .Zmax "expanded open"
 .Xsymmetry "none"
 .Ysymmetry "none"
 .Zsymmetry "none"
End With''')
    mon = ""
    for f in FREQS:
        mon += f'''
With Monitor
 .Reset
 .Name "farfield (f={f})"
 .Domain "Frequency"
 .FieldType "Farfield"
 .MonitorValue "{f}"
 .ExportFarfieldSource "False"
 .UseSubvolume "False"
 .Create
End With'''
    h.add("farfield monitors", mon)
    exc = "".join(f'\n .ExcitationPortMode "{i}", "1", "1.0", "0.0", "default", "True"' for i in range(1, N + 1))
    h.add("solver", f'''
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
 .SteadyStateLimit "-35"
 .AutoNormImpedance "False"
 .StimulationPort "Selected"
 .ResetExcitationModes
 .SimultaneousExcitation "True"
 .SetSimultaneousExcitAutoLabel "False"
 .SetSimultaneousExcitationLabel "equal"
 .SetSimultaneousExcitationOffset "Phaseshift"
 .PhaseRefFrequency "14.3"{exc}
End With
With Solver
 .HardwareAcceleration "True"
 .MaximumNumberOfGPUs "1"
End With''')
    prj.save(PRJ, allow_overwrite=True, include_results=False)
    return prj


def export(prj, tag, mlev):
    pf = cst.results.ProjectFile(PRJ, allow_interactive=True)
    tree = pf.get_3d().get_tree_items()
    out = {"m": mlev, "ff": {}, "s": {}}
    match = {}
    for i, m in enumerate(mlev, start=1):
        match[f"mlev{i}"] = max(abs(m), 1e-3)
        match[f"msign{i}"] = 1.0 if m >= 0 else -1.0
    for t in tree:
        if (t.startswith("1D Results\\S-Parameters\\") and t.endswith(",equal")) or \
                t.startswith("1D Results\\Power\\Excitation [equal]"):
            try:
                x, y = read_1d(PRJ, t, match=match)
                out["s"][t] = {"f": x, "y": [[v.real, v.imag] for v in y]}
            except Exception as e:
                print("skip", t, e)
    ffs = [n for n in farfield_names(prj) if n.endswith("[equal]")]
    print("farfields:", ffs)
    for ff in ffs:
        out["ff"][ff] = {str(phi): farfield_cut(prj, ff, phi) for phi in (0, 90)}
    with open(os.path.join(ROOT, "results", f"array_{tag}.json"), "w") as fo:
        json.dump(out, fo)
    print("exported", tag, flush=True)


if __name__ == "__main__":
    mode = sys.argv[1]
    de = get_de()
    if mode == "build":
        for _ in de.list_open_projects():
            de.active_project().close()
        build(de, rod_par())
        print("built", PRJ)
        sys.exit()
    tag = sys.argv[2]
    mlev = [float(v) for v in sys.argv[3].split(",")]
    assert len(mlev) == N
    de, prj = de_for(PRJ)
    for i, m in enumerate(mlev, start=1):
        prj.model3d.StoreParameter(f"mlev{i}", max(abs(m), 1e-3))
        prj.model3d.StoreParameter(f"msign{i}", 1.0 if m >= 0 else -1.0)
    prj.model3d.full_history_rebuild()
    t0 = time.time()
    prj.model3d.run_solver()
    print(f"solved in {time.time()-t0:.0f} s", flush=True)
    prj.model3d.Save()
    export(prj, tag, mlev)
