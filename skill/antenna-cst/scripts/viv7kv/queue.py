# -*- coding: utf-8 -*-
"""Последовательная очередь быстрых расчётов (по одному решателю, все ядра): python queue.py <jobs.json>
jobs.json: [[tag, {W, L, ...}], ...]; уже посчитанные (есть pulse7.json) пропускаются. Время каждого - в логе."""
import json
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
D = Path(r"C:\WORK\viv7kv")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
jobs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
script = sys.argv[2] if len(sys.argv) > 2 else "v7fast.py"
t00 = time.time()
for tag, P in jobs:
    if any((D / "runs" / tag / n).exists() for n in ("pulse7.json", "p7.json")):
        continue
    t0 = time.time()
    r = subprocess.run([PY, str(D / script), tag, json.dumps(P)], capture_output=True, text=True, encoding="utf-8",
                       errors="replace", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    lines = [ln for ln in r.stdout.splitlines() if ln.strip()]
    print("%s  [%.1f мин]" % (lines[-1] if lines else "ОШИБКА " + tag + ": " + r.stderr[-400:], (time.time() - t0) / 60),
          flush=True)
print("ГОТОВО, всего %.1f мин" % ((time.time() - t00) / 60), flush=True)
