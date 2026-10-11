# -*- coding: utf-8 -*-
"""Финальная проверка лучшей точки (оптимизатор, без диафрагм).
  cube20  - порты на гранях куба (как поставляется под фланцы), сетка 20
  ext15m40 - порты вынесены на 15 мм (продолжающийся волновод), сетка 40 - строго
  ext10m30 - порты вынесены на 10 мм, сетка 30"""
import shutil
import sys
import threading
import time
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\tee5")
import t5

BEST = dict(xV=14.884, xV3="xV", yV=6.527, zV=34.4, xV2=4.016, zV2=18.633, yV3=7.877,
            zV3=9.312, r1=1.524, h1=2.779, x1=13.638, x2=2.622, z2=6.933, h2=14.496,
            hs=0.908, ls=3.851)
CASES = [("cube20", dict(Lx=17.5, Ly=17.5, Lz=17.5), 20),
         ("ext15m40", dict(Lx=32.5, Ly=32.5, Lz=32.5), 40),
         ("ext10m30", dict(Lx=27.5, Ly=27.5, Lz=27.5), 30)]
OUT = Path(r"C:\WORK\tee5\val3")
OUT.mkdir(exist_ok=True)
lock = threading.Lock()


def run(i, name, over, steps):
    dst = t5.SRC.parent / ("v3_%d.cst" % i)
    with t5.copy_lock:
        for p in (dst, dst.with_suffix("")):
            if p.is_dir():
                shutil.rmtree(p, ignore_errors=True)
            elif p.exists():
                p.unlink()
        shutil.copy2(t5.SRC, dst)
        shutil.copytree(t5.SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                        ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp"))
    t0 = time.time()
    de = ci.DesignEnvironment()
    try:
        de.set_quiet_mode(True)
    except Exception:
        pass
    try:
        prj = de.open_project(str(dst))
        t5.V(prj, "\n".join('  StoreParameter "%s", "%s"' % (k, v if isinstance(v, str) else repr(float(v)))
                            for k, v in {**BEST, **over}.items()) +
             "\n  On Error Resume Next\n  DeleteResults\n  On Error GoTo 0\n"
             "  RebuildOnParametricChange False, False")
        t5.V(prj, '  With MeshSettings\n    .SetMeshType "Hex"\n'
                  '    .Set "StepsPerWaveNear", "%d"\n    .Set "StepsPerWaveFar", "%d"\n'
                  '  End With\n  Mesh.Update' % (steps, steps))
        t5.SOLVE_TIMEOUT = 5400
        m = t5.solve_eval(prj, OUT, name)
    except Exception as e:
        m = dict(error=str(e).strip().splitlines()[-1][:120])
    de.close()
    with lock:
        if "error" in m:
            print("%-9s ОШИБКА %s" % (name, m["error"]), flush=True)
        else:
            print("%-9s 1:%.3f 2:%.3f 3:%.3f 4:%.3f   макс %.3f  (%.1f мин)"
                  % (name, m["p1"][0], m["p2"][0], m["p3"][0], m["p4"][0], m["obj"],
                     (time.time() - t0) / 60), flush=True)


t5.SRC = Path(r"C:\WORK\tee5\tee5.cst")
t5.BAND = (13.6, 14.4)
ts = [threading.Thread(target=run, args=(i, n, o, s)) for i, (n, o, s) in enumerate(CASES)]
for t in ts:
    t.start()
for t in ts:
    t.join()
