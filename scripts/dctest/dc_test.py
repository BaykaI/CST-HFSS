# -*- coding: utf-8 -*-
"""Проверка кластера CST DC: одна точка параметрического перебора с распределённым расчётом.
Модель - отрезок гребневого волновода (fps/work/t_st_rc.cst, копия). Свой экземпляр CST, чужие не трогаются.
  dc_test.py [TD|FD]"""
import atexit
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci
import cst.results as cr

SOLVER = sys.argv[1] if len(sys.argv) > 1 else "TD"
W = Path(r"C:\WORK\dctest")
src = Path(r"C:\WORK\fps\work\t_st_rc.cst")
TAG = sys.argv[2] if len(sys.argv) > 2 else "0"
dst = W / ("dc_%s_%s.cst" % (SOLVER, TAG))
for p in (dst, dst.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()
shutil.copy2(src, dst)
shutil.copytree(src.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))
de = ci.DesignEnvironment()
atexit.register(lambda: de.close() if de.is_connected() else None)
de.set_quiet_mode(True)
print("свой DE pid", de.pid(), flush=True)
prj = de.open_project(str(dst))
V = lambda c, t=1800: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
V('  StoreParameter "ci", "1"')
prj.model3d.add_to_history("distributed computing", '''With Solver
.UseParallelization "True"
.MaximumNumberOfThreads "1024"
.RemoteCalculation "False"
.UseDistributedComputing "False"
.DistributeMatrixCalculation "False"
.MPIParallelization "False"
.HardwareAcceleration "False"
End With
UseDistributedComputingForParameters "True"
MaxNumberOfDistributedComputingParameters "8"
UseDistributedComputingMemorySetting "False"
UseDistributedComputingSharedDirectory "False"''')
if SOLVER == "FD":
    V('  ChangeSolverType "HF Frequency Domain"\n  With FDSolver\n    .Reset\n    .SetMethod "Tetrahedral", "General purpose"\n  End With\n'
      '  With Mesh\n    .MeshType "Tetrahedral"\n  End With')
prj.save()
V('  With ParameterSweep\n    .SetSimulationType "%s"\n    .UseDistributedComputing "True"\n'
  '    .DeleteAllSequences\n    .AddSequence "S"\n    .AddParameter_ArbitraryPoints "S", "ci", "1"\n  End With'
  % ("Transient" if SOLVER == "TD" else "Frequency"))
t0 = time.time()
try:
    V("  ParameterSweep.Start", 1500)
    ok = True
except Exception as e:
    ok = False
    print("ошибка запуска перебора:", str(e)[:300], flush=True)
dt = time.time() - t0
prj.save()
de.close()
m3 = cr.ProjectFile(str(dst), allow_interactive=True).get_3d()
ids = m3.get_run_ids("1D Results\\S-Parameters\\S2,1", skip_nonparametric=True) if ok else []
print("решатель %s: перебор %s за %.0f с, результатов: %d (run ids %s)" % (SOLVER, "прошёл" if ok else "УПАЛ", dt, len(ids), ids), flush=True)
if ids:
    it = m3.get_result_item("1D Results\\S-Parameters\\S2,1", run_id=ids[-1])
    y = [abs(complex(v)) for v in it.get_ydata()]
    print("  |S21| мин/макс: %.4f / %.4f (отрезок без потерь: ожидается ~1)" % (min(y), max(y)), flush=True)
print("DONE", flush=True)
