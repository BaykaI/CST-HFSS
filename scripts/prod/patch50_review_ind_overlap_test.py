# -*- coding: utf-8 -*-
"""Проверка: в производственной модели штырь (solid4) и переходы SMA (smavia*) пересекают плату А (solid6, FR4),
не вставлены (Insert). Вариант с явным Solid.Insert -> сравнить КСВН с prod_ffm. Расчёт на кластере CST DC (solve_dc)."""
import shutil, sys, time, json
from pathlib import Path
import numpy as np
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as D
import cst.interface as ci

W = Path(r"C:\WORK\prod\patch50\review_ind\ovl")
if W.exists():
    shutil.rmtree(W, ignore_errors=True)
W.mkdir(parents=True)
p = W / "ovl.cst"
shutil.copy2(r"C:\WORK\prod\patch50\pkgcst\Patch_Uslot_5.0-6.0GHz_KB6160.cst", p)
de = ci.DesignEnvironment(); de.set_quiet_mode(True)
log = open(W / "log.txt", "w", encoding="utf-8")
try:
    prj = de.open_project(str(p))
    code = ['Solid.Insert "component1:solid6", "component1:solid4"'] + \
           ['Solid.Insert "component1:solid6", "component1:smavia%d"' % i for i in range(1, 5)]
    prj.model3d.add_to_history("insert pin and SMA vias into board A", "\n".join(code))
    mons = ['Monitor.Delete "farfield (f=%g)"' % f for f in (4.5, 4.8, 4.9, 5, 5.1, 5.2, 5.3, 5.4, 5.5, 5.6, 5.7, 5.8, 5.9, 6, 6.1, 6.2)]
    mons.append('Monitor.Delete "h-field (f=5.5)"')
    prj.model3d.add_to_history("delete monitors (speed)", "\n".join(mons))
    prj.save()
    r = D.solve_dc(prj, str(p), timeout=5400)
    log.write("%r\n" % (r,)); log.flush()
    f, s = D.read_s11(str(p))
    np.savez(W / "s11.npz", f=f, s11=s)
    g = np.abs(s); v = (1 + g) / (1 - g); m = (f >= 5) & (f <= 6)
    b = np.load(r"C:\WORK\prod\patch50\runs\prod_ffm\s11.npz"); gb = np.abs(b["s11"]); vb = (1 + gb) / (1 - gb)
    log.write("vmax insert %.4f, prod_ffm %.4f, max|dV| %.4f\n" % (v[m].max(), vb[(b["f"] >= 5) & (b["f"] <= 6)].max(),
                                                                  np.max(np.abs(np.interp(f, b["f"], vb) - v)[m])))
    prj.close()
except Exception as ex:
    log.write("ERR %r\n" % ex)
finally:
    log.close()
    de.close()
open(W / "done.flag", "w").write("1")
