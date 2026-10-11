# -*- coding: utf-8 -*-
"""Доводка тройника на 14,3 ГГц: поиск по образцу ps143, решатель - на кластере
в режиме удалённого расчёта (DC Remote calculation).

Распределённый параметрический перебор CST теряет часть результатов при сборке,
поэтому каждый свой экземпляр CST считает одну точку как обычный расчёт
(параметры, перестройка, сетка - локально), но сам решатель уходит на свободный
узел кластера и результат возвращается как у локального расчёта. Экспорт кривых -
прежний (t5.solve_eval).

Первый запуск: создаёт tee5_rc.cst - копию tee5_final.cst с включённым удалённым
расчётом. Состояние поиска - общее с ps143 (ps143/state.json)."""
import shutil
import sys
from pathlib import Path

import cst.interface as ci

sys.path.insert(0, r"C:\WORK\tee5")
import t5
import ps143

RC = Path(r"C:\WORK\tee5\tee5_rc.cst")
REMOTE = '''With Solver
.UseParallelization "True"
.MaximumNumberOfThreads "1024"
.MaximumNumberOfCPUDevices "2"
.RemoteCalculation "True"
.UseDistributedComputing "False"
.DistributeMatrixCalculation "False"
.MPIParallelization "False"
.AutomaticMPI "False"
.HardwareAcceleration "False"
End With
UseDistributedComputingForParameters "False"'''


def make_rc():
    src = Path(r"C:\WORK\tee5\tee5_final.cst")
    for p in (RC, RC.with_suffix("")):
        if p.is_dir():
            shutil.rmtree(p, ignore_errors=True)
        elif p.exists():
            p.unlink()
    shutil.copy2(src, RC)
    shutil.copytree(src.with_suffix(""), RC.with_suffix(""), dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns("*.lok", "Temp", "ModelCache", "*.tmp", "Result"))
    de = ci.DesignEnvironment()
    de.set_quiet_mode(True)
    prj = de.open_project(str(RC))
    prj.model3d.add_to_history("remote calculation", REMOTE)
    prj.save()
    de.close()


if __name__ == "__main__":
    if "--make" in sys.argv or not RC.exists():
        make_rc()
    t5.SRC = RC
    t5.SOLVE_TIMEOUT = 900
    ps143.NWORK = int(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1].isdigit() else 8
    ps143.main(30)
