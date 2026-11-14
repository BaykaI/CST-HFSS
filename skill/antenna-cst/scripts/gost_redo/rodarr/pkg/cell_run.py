# -*- coding: utf-8 -*-
"""Пересчёт ячейки бесконечной решётки (unit cell + Флоке) с итоговыми размерами в КОПИИ проекта.
  python cell_run.py <src.cst> <dst_name> '<json params>' "th,ph;th,ph;..."
-> pkg\\work\\<dst_name>.cst (с результатами всех углов) и pkg\\work\\<dst_name>_s11.json"""
import json
import os
import shutil
import sys
import time

sys.path.append(r"C:\Program Files (x86)\CST Studio Suite 2024\AMD64\python_cst_libraries")
import cst.interface as ci  # noqa: E402
import cst.results as cr  # noqa: E402

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array"
WORK = os.path.join(ROOT, "pkg", "work")
src, name, par = sys.argv[1], sys.argv[2], json.loads(sys.argv[3])
scans = [tuple(float(v) for v in t.split(",")) for t in sys.argv[4].split(";")]
SRC = os.path.join(ROOT, src)
DST = os.path.join(WORK, name + ".cst")
for p in (DST, DST[:-4]):
    if os.path.isdir(p):
        shutil.rmtree(p, ignore_errors=True)
    elif os.path.exists(p):
        os.unlink(p)
shutil.copy2(SRC, DST)
shutil.copytree(SRC[:-4], DST[:-4], ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))

old = set(ci.running_design_environments())
de = ci.DesignEnvironment.new()
de.set_quiet_mode(True)
print("pid", sorted(set(ci.running_design_environments()) - old), flush=True)
prj = de.open_project(DST)
for k, v in par.items():
    prj.model3d.StoreParameter(k, v)
res = {}
TP = r"1D Results\S-Parameters\S1(1),1(1)"
for th, ph in scans:
    prj.model3d.StoreParameter("th_s", th)
    prj.model3d.StoreParameter("ph_s", ph)
    prj.model3d.full_history_rebuild()
    t0 = time.time()
    prj.model3d.run_solver()
    prj.save()
    pf = cr.ProjectFile(DST, allow_interactive=True)
    m3 = pf.get_3d()
    rid = None
    for r in sorted(m3.get_run_ids(TP), reverse=True):
        pc = m3.get_parameter_combination(r)
        if all(abs(float(pc[k]) - float(v)) < 1e-6 for k, v in dict(par, th_s=th, ph_s=ph).items() if k in pc):
            rid = r
            break
    it = m3.get_result_item(TP, run_id=rid)
    f, s = list(it.get_xdata()), [complex(v) for v in it.get_ydata()]
    g = [abs(z) for z in s]
    w = max(gg for x, gg in zip(f, g) if 13.585 <= x <= 15.015)
    res["%g,%g" % (th, ph)] = {"f": f, "s11": [[z.real, z.imag] for z in s], "run": rid}
    print("scan (%g,%g): КСВН макс. в полосе %.3f  (%.0f с, run %s)" % (th, ph, (1 + w) / (1 - w), time.time() - t0, rid), flush=True)
    json.dump({"par": par, "res": res}, open(os.path.join(WORK, name + "_s11.json"), "w"))
prj.model3d.StoreParameter("th_s", 0.0)
prj.model3d.StoreParameter("ph_s", 0.0)
prj.save()
prj.close()
de.close()
print("готово", DST)
