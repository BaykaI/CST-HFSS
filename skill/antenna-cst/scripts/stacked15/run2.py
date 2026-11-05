# -*- coding: utf-8 -*-
"""Добавить пробник дальнего поля на оси (theta=0) и пересчитать — эллиптичность по частоте сплошной кривой."""
import sys, os, time, glob
sys.stdout.reconfigure(encoding="utf-8")
sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2026\AMD64\python_cst_libraries")
import cst.interface as ci
P = r"C:\WORK\stacked15\work\Stacked Patch 1,5.cst"
for f in glob.glob(r"C:\WORK\stacked15\work\**\*.lok", recursive=True): os.remove(f)
de = ci.DesignEnvironment.new(); print("pid", de.pid(), flush=True)
try:
    prj = de.open_project(P); m = prj.model3d
    m.add_to_history("farfield probe axis",
        'With Probe\n.Reset\n.AutoLabel 1\n.Field "efarfield"\n.SetCoordinateSystemType "Spherical"\n'
        '.SetPosition1 "0"\n.SetPosition2 "0"\n.SetPosition3 "100000"\n.Orientation "All"\n.Origin "zero"\n.Create\nEnd With')
    t0 = time.time(); m.run_solver(); print("решатель %.0f с" % (time.time() - t0), flush=True)
    prj.save(); prj.close()
finally:
    de.close()
print("ГОТОВО", flush=True)
