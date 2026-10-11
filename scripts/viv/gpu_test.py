# -*- coding: utf-8 -*-
"""Сравнение скорости временного решателя: процессор и видеокарта (RTX 4070 SUPER).
Эталон - модель полосы strip/sA.cst (4 возбуждения, на процессоре ~1 мин).
  gpu_test.py <cpu|gpu>"""
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

mode = sys.argv[1]
src = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(r"C:\WORK\viv\strip\sA.cst")
dst = Path(r"C:\WORK\viv\work\gputest_%s_%s.cst" % (mode, src.stem))
for p in (dst, dst.with_suffix("")):
    if p.is_dir():
        shutil.rmtree(p, ignore_errors=True)
    elif p.exists():
        p.unlink()
shutil.copy2(src, dst)
shutil.copytree(src.with_suffix(""), dst.with_suffix(""), dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))
de = ci.DesignEnvironment()
de.set_quiet_mode(True)
prj = de.open_project(str(dst))
V = lambda c, t=3600: prj.schematic.execute_vba_code("Sub Main()\n" + c + "\nEnd Sub\n", timeout=t)
prj.model3d.add_to_history("acceleration %s" % mode, '''With Solver
.UseParallelization "True"
.MaximumNumberOfThreads "1024"
.MaximumNumberOfCPUDevices "2"
.RemoteCalculation "False"
.UseDistributedComputing "False"
.HardwareAcceleration "%s"
.MaximumNumberOfGPUs "1"
End With''' % ("True" if mode == "gpu" else "False"))
if len(sys.argv) > 2:          # большая модель: одно возбуждение (порт 28), без дальнего поля
    V('  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n'
      '    .Set "StepsPerWaveFar", "20"\n  End With\n  On Error Resume Next\n'
      '  Monitor.Delete "farfield (f=13.5)"\n  Monitor.Delete "farfield (f=14.25)"\n  Monitor.Delete "farfield (f=15)"\n'
      '  On Error GoTo 0\n  With Solver\n    .StimulationPort "Selected"\n    .ResetExcitationModes\n'
      '    .ActivateExcitation "portmode", "28", "1", "True"\n  End With')
V("  Mesh.Update")
t0 = time.time()
V("  Dim ok As Boolean\n  ok = Solver.Start")
dt = time.time() - t0
prj.save()
de.close()
out = (dst.with_suffix("") / "Result" / "output.txt").read_text(errors="replace")
acc = [l.strip() for l in out.splitlines() if "GPU" in l or "ccelerat" in l][:6]
print("%s: решатель %.1f с" % (mode, dt))
print("\n".join(acc))
