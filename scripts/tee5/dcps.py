# -*- coding: utf-8 -*-
"""Доводка тройника на 14,3 ГГц: поиск по образцу из ps143, но каждый раунд
считается на кластере CST DC одним параметрическим перебором.

Все точки раунда кодируются индексом ci: каждый геометрический параметр задаётся
выражением Choose(ci, v1, v2, ..., vN), перебор идёт по ci = 1..N, варианты
раздаются по узлам (UseDistributedComputingForParameters). Результат каждого
варианта читается через cst.results по run id -> ci. Варианты без результата
(упавшее на узле задание) пересчитываются, до двух повторов.

Состояние поиска - общее с ps143 (ps143/state.json): продолжение с того же места.
Один свой экземпляр CST в тихом режиме, чужие не трогаются."""
import math
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci
import cst.results as cr

sys.path.insert(0, r"C:\WORK\tee5")
import t5
import ps143

PRJ = Path(r"C:\WORK\tee5\dcps\teeDC.cst")
GEOM = ["xV", "yV", "zV", "xV2", "zV2", "r1", "x1", "hs", "ls", "yV3", "zV3", "x2", "z2", "h1", "h2"]
DC = '''With Solver
.UseParallelization "True"
.MaximumNumberOfThreads "1024"
.MaximumNumberOfCPUDevices "2"
.RemoteCalculation "False"
.UseDistributedComputing "False"
.MaxNumberOfDistributedComputingPorts "64"
.DistributeMatrixCalculation "False"
.MPIParallelization "False"
.AutomaticMPI "False"
.HardwareAcceleration "False"
End With
UseDistributedComputingForParameters "True"
MaxNumberOfDistributedComputingParameters "64"
UseDistributedComputingMemorySetting "False"
MinDistributedComputingMemoryLimit "0"
UseDistributedComputingSharedDirectory "False"'''

_st = dict(prj=None, de=None, seen=set())


def V(code, t=900):
    return _st["prj"].schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)


def open_project():
    for p in (PRJ, PRJ.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    PRJ.parent.mkdir(exist_ok=True)
    shutil.copy2(t5.SRC, PRJ)
    shutil.copytree(t5.SRC.with_suffix(""), PRJ.with_suffix(""), dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    _st["de"], _st["prj"] = de, de.open_project(str(PRJ))
    V("\n".join('  StoreParameter "%s", "%s"' % kv for kv in t5.BASE.items()) +
      '\n  StoreParameter "ci", "1"\n  RebuildOnParametricChange False, False', 1800)
    _st["prj"].model3d.add_to_history("distributed computing", DC)
    V('  With MeshSettings\n    .SetMeshType "Hex"\n'
      '    .Set "StepsPerWaveNear", "%d"\n    .Set "StepsPerWaveFar", "%d"\n  End With'
      % (t5.MESH_STEPS, t5.MESH_STEPS))
    _st["prj"].save()


def metrics(it_by_port):
    m = {}
    for k in (1, 2, 3, 4):
        x, y = it_by_port[k]
        band = [(s, f) for f, s in zip(x, y) if t5.BAND[0] <= f <= t5.BAND[1]]
        s, f = max(band)
        m["p%d" % k] = (round(t5.vswr(s), 3), round(f, 3))
    m["obj"] = max(m["p%d" % k][0] for k in (1, 2, 3, 4))
    return m


def dc_sweep(points):
    n = len(points)
    code = ['  StoreParameter "ci", "1"']
    for g in GEOM:
        vals = ", ".join("%.4f" % float(p[g]) for _, p in points)
        code.append('  StoreParameter "%s", "Choose(ci, %s)"' % (g, vals))
    code.append("  RebuildOnParametricChange False, False")
    V("\n".join(code), 1800)
    V('  With ParameterSweep\n    .SetSimulationType "Transient"\n'
      '    .UseDistributedComputing "True"\n'
      '    .DeleteAllSequences\n    .AddSequence "S"\n'
      '    .AddParameter_ArbitraryPoints "S", "ci", "%s"\n  End With'
      % ";".join(str(i + 1) for i in range(n)))
    t0 = time.time()
    V("  ParameterSweep.Start", 7200)
    _st["prj"].save()
    m3 = cr.ProjectFile(str(PRJ), allow_interactive=True).get_3d()
    got = {}
    for rid in m3.get_run_ids("1D Results\\S-Parameters\\S2,2", skip_nonparametric=True):
        if rid in _st["seen"]:
            continue
        _st["seen"].add(rid)
        c = int(round(m3.get_parameter_combination(rid).get("ci", 0)))
        if not 1 <= c <= n:
            continue
        try:
            curves = {}
            for k in (1, 2, 3, 4):
                it = m3.get_result_item("1D Results\\S-Parameters\\S%d,%d" % (k, k), run_id=rid)
                curves[k] = (list(it.get_xdata()),
                             [20 * math.log10(max(abs(complex(v)), 1e-12)) for v in it.get_ydata()])
            got[points[c - 1][0]] = metrics(curves)
        except Exception as e:
            got[points[c - 1][0]] = dict(error=str(e)[:80])
    print("    кластер: %d вариантов за %.1f мин, получено %d"
          % (n, (time.time() - t0) / 60, sum("obj" in v for v in got.values())), flush=True)
    return got


def evaluate(points):
    if _st["prj"] is None:
        open_project()
    res, todo = {}, list(points)
    for attempt in range(3):
        if not todo:
            break
        got = dc_sweep(todo)
        for k, _ in todo:
            res[k] = got.get(k, dict(error="нет результата с кластера"))
        todo = [(k, p) for k, p in todo if "obj" not in res[k]]
        if todo:
            print("    без результата %d, повтор" % len(todo), flush=True)
    return res


if __name__ == "__main__":
    ps143.evaluate = evaluate
    ps143.pool_worker = lambda wid: None
    try:
        ps143.main(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
    finally:
        if _st["de"] is not None:
            try:
                _st["prj"].save()
                _st["de"].close()
            except Exception:
                pass
