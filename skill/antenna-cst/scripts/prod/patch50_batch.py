# -*- coding: utf-8 -*-
"""Очередь расчётов run_case.py по N параллельно (каждый - свой процесс и свой DE).
  batch.py <cases.json> [N]      cases.json: [[tag, spec], ...]; пропускает теги с готовым metrics.json"""
import json
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(r"C:\WORK\prod\patch50")
cases = json.load(open(sys.argv[1], encoding="utf-8"))
N = int(sys.argv[2]) if len(sys.argv) > 2 else 3
todo = [(t, s) for t, s in cases if not (ROOT / "runs" / t / "metrics.json").exists()]
run = []
print("в очереди", len(todo), flush=True)
while todo or run:
    while todo and len(run) < N:
        t, s = todo.pop(0)
        lo = open(ROOT / "logs" / (t + ".out"), "w", encoding="utf-8")
        p = subprocess.Popen([sys.executable, str(ROOT / "run_case.py"), t, json.dumps(s)], stdout=lo, stderr=subprocess.STDOUT,
                             env=dict(__import__("os").environ, PYTHONIOENCODING="utf-8"))
        run.append((t, p, lo, time.time()))
        print("старт", t, flush=True)
        time.sleep(20)
    for r in run[:]:
        t, p, lo, t0 = r
        if p.poll() is not None:
            lo.close(); run.remove(r)
            ok = (ROOT / "runs" / t / "metrics.json").exists()
            m = json.load(open(ROOT / "runs" / t / "metrics.json", encoding="utf-8")) if ok else {}
            print("готов" if ok else "ОШИБКА", t, "код", p.returncode, "%.1f мин" % ((time.time() - t0) / 60),
                  ("КСВН %.3f" % m["vswr_max"]) if ok else "", flush=True)
    time.sleep(5)
print("ВСЁ", flush=True)
