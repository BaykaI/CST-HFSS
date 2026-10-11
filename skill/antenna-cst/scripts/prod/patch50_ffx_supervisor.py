# -*- coding: utf-8 -*-
"""Надзор за выгрузкой ДН: запускает ff_export.py <tag>, при отсутствии нового файла ff_*.txt дольше STALL секунд
убивает СВОЁ дерево процессов (taskkill /T по pid своего подпроцесса) и перезапускает (выгрузка продолжается с места).
  ffx_supervisor.py <tag> [stall_s=480] [попыток=6]"""
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\prod\patch50")
tag = sys.argv[1]
STALL = int(sys.argv[2]) if len(sys.argv) > 2 else 480
TRIES = int(sys.argv[3]) if len(sys.argv) > 3 else 6
d = ROOT / "runs" / tag
env = dict(os.environ, PYTHONIOENCODING="utf-8")


def nfiles():
    return len(list(d.glob("cal_*.txt")))


for attempt in range(1, TRIES + 1):
    if (d / "metrics.json").exists() and (d / "ff.npz").exists():
        break
    lo = open(ROOT / "logs" / ("ffx_%s_%d.out" % (tag, attempt)), "w", encoding="utf-8")
    p = subprocess.Popen([sys.executable, str(ROOT / "ff_export.py"), tag], stdout=lo, stderr=subprocess.STDOUT, env=env)
    last_n, last_t = nfiles(), time.time()
    print("попытка", attempt, "pid", p.pid, "готово частот", last_n, flush=True)
    while p.poll() is None:
        time.sleep(10)
        n = nfiles()
        if n != last_n:
            last_n, last_t = n, time.time()
            print("  частот выгружено", n, flush=True)
        if time.time() - last_t > STALL:
            print("  зависание > %d с - перезапуск" % STALL, flush=True)
            subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
            time.sleep(5)
            break
    lo.close()
    if p.poll() is not None and p.returncode == 0 and (d / "metrics.json").exists():
        print("готово", tag, flush=True)
        break
print("КОНЕЦ", tag, "ff.npz" if (d / "ff.npz").exists() else "БЕЗ ff.npz", flush=True)
