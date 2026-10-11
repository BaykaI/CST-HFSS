# -*- coding: utf-8 -*-
"""Запуск n рабочих по файлу заданий: python pool.py jobs.json n  (лог: logs/<имя заданий>_w<i>.log)"""
import subprocess
import sys
from pathlib import Path

jobs, n = sys.argv[1], int(sys.argv[2])
py = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
name = Path(jobs).stem
procs = []
for i in range(n):
    log = open(r"C:\WORK\viv12kv\logs\%s_w%d.log" % (name, i), "w", encoding="utf-8")
    procs.append(subprocess.Popen([py, r"C:\WORK\viv12kv\worker.py", jobs, str(i), str(n)], stdout=log,
                                  stderr=subprocess.STDOUT, env=dict(__import__("os").environ, PYTHONIOENCODING="utf-8")))
for p in procs:
    p.wait()
print("пул %s завершён" % name, flush=True)
