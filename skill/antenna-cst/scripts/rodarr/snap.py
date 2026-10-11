"""Export images of the 3D model of an open CST project.
usage: python snap.py <pid> <project.cst> <outprefix> [views comma list] [rotations e.g. 'up,left']"""
import sys
from cstlib import *

pid, prjname, pref = int(sys.argv[1]), sys.argv[2], sys.argv[3]
views = (sys.argv[4] if len(sys.argv) > 4 else "Perspective,Top").split(",")
rot = [r for r in (sys.argv[5] if len(sys.argv) > 5 else "").split(",") if r]
cut = sys.argv[6] if len(sys.argv) > 6 else ""          # e.g. "y:0.5" -> section normal y at 50 %
path = os.path.join(ROOT, prjname)
de = cst.interface.DesignEnvironment.connect(pid)
prj = None
for p in de.list_open_projects():
    if os.path.normcase(p) == os.path.normcase(path):
        prj = de.get_open_project(p)
prj = prj or de.open_project(path)
prj.activate()
outdir = os.path.join(ROOT, "results", "img")
os.makedirs(outdir, exist_ok=True)
for v in views:
    f = os.path.join(outdir, f"{pref}_{v.lower()}.png")
    cutcmd = ""
    if cut:
        nrm, ratio = cut.split(":")
        cutcmd = (f'Plot.CutPlaneNormal "{nrm}"\nPlot.CutPlaneRatio {ratio}\n'
                  f'Plot.AbovePlaneMode "hide"\nPlot.ShowCutPlane True\n')
    else:
        cutcmd = "Plot.ShowCutPlane False\n"
    body = f'''SelectTreeItem "Components"
Plot.DrawBox False
''' + cutcmd + f'''
Plot.RestoreView "{v}"
''' + "".join(f'Plot.Rotate "{r}"\n' for r in (rot if v == "Perspective" else [])) + f'''Plot.ZoomToStructure
Plot.Update
Plot.ExportImage "{f}", 1600, 1100
res = "ok"'''
    print(v, vba_eval(prj, body), f, flush=True)
