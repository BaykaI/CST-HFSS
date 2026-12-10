# -*- coding: utf-8 -*-
"""Цепочка проверочных расчётов FD по одному (на процессоре только один свой решатель).
  python -B chain.py [--after PID]"""
import ctypes
import subprocess
import sys
import time
from pathlib import Path

FD = Path(r"C:\WORK\cube_ant\fdcheck")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
JOBS = [
    # (сделано 22:12) вариант с цилиндрами из вакуума у паек: на тетраэдрах должен совпасть с номиналом
    # ["run", "S1_f3", "--out", "S1_f3_fd"],
    # сходимость самого FD: строже критерий и мельче начальная сетка; не больше 10 проходов (память прямого
    # решателя растёт быстрее числа неизвестных, свободно около 25 ГБ)
    ["run", "S1_e2", "--out", "S1_e2_fd_x", "--dS", "0.003", "--checks", "3", "--cpw", "10", "--cpb", "20",
     "--maxp", "10"],
    # открытая граница: PML вместо SIBC
    ["run", "S1_e2", "--out", "S1_e2_fd_pml", "--bc", "PML"],
]


def alive(pid):
    k32 = ctypes.windll.kernel32
    h = k32.OpenProcess(0x1000, False, int(pid))
    if not h:
        return False
    code = ctypes.c_ulong()
    k32.GetExitCodeProcess(h, ctypes.byref(code))
    k32.CloseHandle(h)
    return code.value == 259


def main():
    if "--after" in sys.argv:
        pid = int(sys.argv[sys.argv.index("--after") + 1])
        while alive(pid):
            time.sleep(10)
    for job in JOBS:
        if (FD / "STOP_chain").exists():
            break
        out = FD / ("_chain_%s.txt" % job[job.index("--out") + 1])
        with open(out, "w", encoding="utf-8") as fh:
            r = subprocess.run([PY, "-B", str(FD / "fdcheck.py")] + job, stdout=fh, stderr=subprocess.STDOUT,
                               cwd=str(FD))
        with open(FD / "fdcheck.log", "a", encoding="utf-8") as fh:
            fh.write(time.strftime("%d.%m %H:%M:%S ") + "цепочка: %s -> код %d\n" % (" ".join(job), r.returncode))


if __name__ == "__main__":
    main()
