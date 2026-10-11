# -*- coding: utf-8 -*-
"""Проверка найденной точки: честность портов и сходимость сетки.
  ref    - как найдено (порты на гранях куба, сетка 20 шагов на длину волны)
  ext    - те же элементы, порты вынесены на 15 мм наружу (Lx, Ly, Lz = 32,5):
           при честных портах модули S не меняются
  mesh30 - сетка 30 шагов на длину волны
  mesh40 - сетка 40 шагов на длину волны
Каждый случай - свой экземпляр CST в своём потоке; чужие экземпляры не трогаются."""
import shutil
import sys
import threading
import time
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\tee5")
import t5

BEST = dict(Lx=17.5, Ly=17.5, Lz=17.5, xV=15, yV=6.31, zV=34.4, xV2=3.7, zV2=17.15,
            xV3=15, yV3=7.28, zV3=9, r1=1.325, h1=2.6, x1=13.505, x2=3, z2=7.2,
            h2=13.8, hs=0.8, ls=3.7)
CASES = [("ref", {}, 20), ("ext", dict(Lx=32.5, Ly=32.5, Lz=32.5), 20),
         ("mesh30", {}, 30), ("mesh40", {}, 40)]
OUT = Path(r"C:\WORK\tee5\val2")
OUT.mkdir(exist_ok=True)
lock = threading.Lock()


def run(i, name, over, steps):
    dst = t5.SRC.parent / ("vv%d.cst" % i)
    with t5.copy_lock:
        for p in (dst, dst.with_suffix("")):
            if p.is_dir():
                shutil.rmtree(p, ignore_errors=True)
            elif p.exists():
                p.unlink()
        shutil.copy2(t5.SRC, dst)
        if t5.SRC.with_suffix("").is_dir():
            shutil.copytree(t5.SRC.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp"))
    t0 = time.time()
    de = ci.DesignEnvironment()
    try:
        prj = de.open_project(str(dst))
        t5.set_params(prj, {**BEST, **over})
        t5.V(prj, '  With MeshSettings\n    .SetMeshType "Hex"\n'
                  '    .Set "StepsPerWaveNear", "%d"\n    .Set "StepsPerWaveFar", "%d"\n'
                  '  End With\n  Mesh.Update' % (steps, steps))
        m = t5.solve_eval(prj, OUT, name)
    except Exception as e:
        m = dict(error=str(e).strip().splitlines()[-1][:120])
    de.close()
    with lock:
        if "error" in m:
            print("%-7s ОШИБКА %s" % (name, m["error"]), flush=True)
        else:
            print("%-7s 1:%.3f(%.2f) 2:%.3f(%.2f) 3:%.3f 4:%.3f   макс %.3f  (%.1f мин)"
                  % (name, m["p1"][0], m["p1"][1], m["p2"][0], m["p2"][1], m["p3"][0], m["p4"][0],
                     m["obj"], (time.time() - t0) / 60), flush=True)


ts = [threading.Thread(target=run, args=(i, n, o, s)) for i, (n, o, s) in enumerate(CASES)]
for t in ts:
    t.start()
for t in ts:
    t.join()
