# -*- coding: utf-8 -*-
"""Чистый проект итогового варианта (без результатов перебора) для передачи: построение, итоговые размеры, мелкая сетка, один расчёт."""
import shutil
from ms2 import *
import ms as _ms
OUT = r"C:\WORK\stacked15\pkg"
os.makedirs(OUT, exist_ok=True)
P = OUT + r"\Antenna_5GHz_CP_metasurface.cst"
shutil.rmtree(P[:-4], ignore_errors=True)
if os.path.exists(P):
    os.remove(P)
BEST = dict(Lp=12.48, c=4.624, ls=2.926, ws_=0.969, wF=2.632, wl=2.219, p=7.847, g=1.238, s=1.58)
_ms.PAR.update(BEST)
de = ci.DesignEnvironment.new()
print("pid", de.pid(), flush=True)
try:
    prj = de.new_mws()
    prj.save(P)
    build2(prj)
    prj.model3d.add_to_history("fine mesh", 'With MeshSettings\n.SetMeshType "Hex"\n.Set "Version", 1%\n.Set "StepsPerWaveNear", "25"\n'
                                            '.Set "StepsPerWaveFar", "25"\n.Set "StepsPerBoxNear", "30"\n.Set "StepsPerBoxFar", "3"\nEnd With')
    prj.save()
    r = run(prj, P, BEST)
    print(line(r), {k: round(v, 2) for k, v in r["arp"].items()}, flush=True)
    prj.save()
    prj.close()
finally:
    de.close()
print("ГОТОВО", flush=True)
