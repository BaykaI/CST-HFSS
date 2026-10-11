"""Helpers for driving CST Studio Suite 2024 from Python."""
import sys, os, time
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst, cst.interface, cst.results

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array"


def get_de(new=False):
    if not new:
        pids = cst.interface.running_design_environments()
        if pids:
            return cst.interface.DesignEnvironment.connect(pids[0])
    return cst.interface.DesignEnvironment.new()


class Hist:
    """Accumulates VBA history blocks and flushes them to a project."""
    def __init__(self, prj):
        self.prj = prj
        self.m3d = prj.model3d
        self.n = 0

    def add(self, name, vba):
        self.n += 1
        self.m3d.add_to_history(f"{self.n:03d} {name}", vba)


def vb(s):
    return s.strip("\n")


def vba_eval(prj, body, outfile=None):
    """Run a VBA snippet that assigns a string to variable `res`; return it (via temp file)."""
    import tempfile
    outfile = outfile or os.path.join(tempfile.gettempdir(), "cst_vba_out.txt")
    code = ("Sub Main\nDim res As String\n" + body +
            f'\nOpen "{outfile}" For Output As #1\nPrint #1, res\nClose #1\nEnd Sub')
    prj.model3d._execute_vba_code(code, timeout=None)
    with open(outfile) as f:
        return f.read().strip()


def bbox(prj, shape):
    body = ("Dim x1 As Double, x2 As Double, y1 As Double, y2 As Double, z1 As Double, z2 As Double\n"
            f'Solid.GetLooseBoundingBoxOfShape "{shape}", x1, x2, y1, y2, z1, z2\n'
            'res = CStr(x1) & " " & CStr(x2) & " " & CStr(y1) & " " & CStr(y2) & " " & CStr(z1) & " " & CStr(z2)')
    return [float(v.replace(",", ".")) for v in vba_eval(prj, body).split()]


def read_1d(prj_path, treepath, run_id=None, match=None):
    """Return (x, y) of a 1D result; y complex.
    match: dict of parameter values -> newest run whose parameter combination matches
    (CST re-uses cached runs when a parameter combination repeats, so max(run_ids) alone is unsafe)."""
    pf = cst.results.ProjectFile(prj_path, allow_interactive=True)
    m3 = pf.get_3d()
    ids = m3.get_run_ids(treepath)
    rid = run_id
    if rid is None:
        rid = max(ids)
        if match:
            for r in sorted(ids, reverse=True):
                pc = m3.get_parameter_combination(r)
                if all(abs(float(pc[k]) - float(v)) < 1e-6 for k, v in match.items() if k in pc):
                    rid = r
                    break
            else:
                raise RuntimeError(f"no run matches {match}")
    it = m3.get_result_item(treepath, run_id=rid)
    return list(it.get_xdata()), [complex(v) for v in it.get_ydata()]


def farfield_cut(prj, ffname, phi, mode="Realized Gain", th_step=1.0):
    """Realized gain (dBi, as returned by CST) along theta in [-180,180] for a given phi-plane.
    Negative theta = (|theta|, phi+180). Returns list of (theta, gain_dBi)."""
    body = f'''
Dim th As Double, v As Variant, i As Long
SelectTreeItem "Farfields\{ffname}"
FarfieldPlot.Reset
FarfieldPlot.SetPlotMode "{mode}"
For th = 0 To 180 Step {th_step}
  FarfieldPlot.AddListEvaluationPoint th, {phi}, 0, "spherical", "frequency", "-1"
Next th
For th = {th_step} To 180 Step {th_step}
  FarfieldPlot.AddListEvaluationPoint th, {phi}+180, 0, "spherical", "frequency", "-1"
Next th
FarfieldPlot.CalculateList "{ffname}"
v = FarfieldPlot.GetList("Spherical abs")
res = ""
For i = LBound(v) To UBound(v)
  res = res & CStr(v(i)) & ";"
Next i'''
    vals = [float(x.replace(",", ".")) for x in vba_eval(prj, body).split(";") if x.strip()]
    n1 = int(round(180 / th_step)) + 1
    ths = [k * th_step for k in range(n1)] + [-(k + 1) * th_step for k in range(len(vals) - n1)]
    pts = sorted(zip(ths, vals))
    return pts


def de_for(prj_path, builder=None):
    """Find the DesignEnvironment that has prj_path open; otherwise start a NEW one and
    open (or build via builder(de)) the project there. Returns (de, prj)."""
    for pid in cst.interface.running_design_environments():
        de = cst.interface.DesignEnvironment.connect(pid)
        for p in de.list_open_projects():
            if os.path.normcase(p) == os.path.normcase(prj_path):
                return de, de.get_open_project(p)
    de = None
    for pid in cst.interface.running_design_environments():  # reuse an idle instance
        d = cst.interface.DesignEnvironment.connect(pid)
        if not d.list_open_projects():
            de = d
            break
    de = de or cst.interface.DesignEnvironment.new()
    if builder is not None:
        return de, builder(de)
    return de, de.open_project(prj_path)


def farfield_names(prj):
    body = """Dim n As String
res = ""
n = Resulttree.GetFirstChildName("Farfields")
While n <> ""
 res = res & Mid(n, 11) & ";"
 n = Resulttree.GetNextItemName(n)
Wend"""
    return [x for x in vba_eval(prj, body).split(";") if x.strip()]
