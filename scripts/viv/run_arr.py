# -*- coding: utf-8 -*-
"""Расчёт полной S-матрицы и диаграмм всех элементов конечной решётки.

  run_arr.py <проект.cst> <метка> [local]

Копия проекта -> work/<метка>.cst, сетка 20 шагов на волну, все порты по
очереди (временной решатель). Без 'local' возбуждения портов раздаются по
кластеру CST DC (UseDistributedComputing решателя). Свой экземпляр CST."""
import shutil
import sys
import time
from pathlib import Path

import cst.interface as ci

W = Path(r"C:\WORK\viv")
src, tag = Path(sys.argv[1]), sys.argv[2]
local = "local" in sys.argv[3:]
dst = W / "work" / (tag + ".cst")
dst.parent.mkdir(exist_ok=True)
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
V = lambda code, t=900: prj.schematic.execute_vba_code("Sub Main()\n" + code + "\nEnd Sub\n", timeout=t)
V('  With MeshSettings\n    .SetMeshType "Hex"\n    .Set "StepsPerWaveNear", "20"\n'
  '    .Set "StepsPerWaveFar", "20"\n  End With')
if "ff1425" in sys.argv[3:]:
    # только дальнее поле 14,25 ГГц (диаграммы элементов в составе решётки)
    V('  On Error Resume Next\n  Monitor.Delete "farfield (f=13.5)"\n  Monitor.Delete "farfield (f=15)"')
if "ffedge" in sys.argv[3:]:
    # только дальнее поле на краях полосы 13,5 и 15 ГГц
    V('  On Error Resume Next\n  Monitor.Delete "farfield (f=14.25)"')
if "noff" in sys.argv[3:]:
    # без дальнего поля: 64 возбуждения x 3 частоты полей перегружают сборку
    # результатов в управляющем экземпляре (зависание 24.09 16:36)
    V('  On Error Resume Next\n' + "\n".join('  Monitor.Delete "farfield (f=%s)"' % f
                                            for f in ("13.5", "14.25", "15")))
prj.model3d.add_to_history("acceleration", '''With Solver
.UseParallelization "True"
.MaximumNumberOfThreads "1024"
.MaximumNumberOfCPUDevices "2"
.RemoteCalculation "False"
.UseDistributedComputing "%s"
.MaxNumberOfDistributedComputingPorts "64"
.DistributeMatrixCalculation "False"
.MPIParallelization "False"
.AutomaticMPI "False"
.HardwareAcceleration "False"
End With
UseDistributedComputingForParameters "False"''' % ("False" if local else "True"))
if "quarter" in sys.argv[3:]:
    # решётка симметрична относительно x = 0 и y = 0: возбуждаем порты одной
    # четверти (i, j < N/2), остальные столбцы S восстанавливаются отражением
    N = int(open(W / "viv_arr8.chk.txt").read().split("ports=")[1].split()[0]) ** 0.5
    N = int(round(N))
    sel = [j * N + i + 1 for j in range(N // 2) for i in range(N // 2)]
    V('  With Solver\n    .StimulationPort "Selected"\n    .ResetExcitationModes\n' +
      "\n".join('    .ActivateExcitation "portmode", "%d", "1", "True"' % k for k in sel) +
      '\n  End With')
    print("возбуждаются порты:", sel, flush=True)
V('  Mesh.Update\n  Dim f As Integer\n  f = FreeFile\n  Open "%s" For Output As #f\n'
  '  Print #f, "mesh cells=" & Mesh.GetNumberOfMeshCells\n  Close #f' % (W / (tag + "_mesh.txt")), 3600)
print(open(W / (tag + "_mesh.txt")).read().strip(), flush=True)
prj.save()
t0 = time.time()
print("старт решателя %s" % time.strftime("%H:%M:%S"), flush=True)
V("  Dim ok As Boolean\n  ok = Solver.Start", 36000)
print("решатель закончил за %.1f мин" % ((time.time() - t0) / 60), flush=True)
prj.save()
de.close()
