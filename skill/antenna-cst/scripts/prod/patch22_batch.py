# -*- coding: utf-8 -*-
"""Последовательный прогон вариантов: расчёт (run_case.py) + выгрузка дальнего поля (extract.py).
  batch.py tag[:ff|:img] ...      (без суффикса - только КСВН)"""
import os
import subprocess
import sys
from pathlib import Path

W = Path(r"C:\WORK\prod\patch22")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
env = dict(os.environ, PYTHONIOENCODING="utf-8")
for arg in sys.argv[1:]:
    tag, _, mode = arg.partition(":")
    if not (W / "runs" / tag / "metrics.json").exists():
        subprocess.run([PY, str(W / "run_case.py"), tag], cwd=W, env=env)
    if mode in ("ff", "img") and (W / "runs" / tag / "metrics.json").exists() and not (W / "runs" / tag / "ff.npz").exists():
        subprocess.run([PY, str(W / "extract.py"), tag] + (["img"] if mode == "img" else []), cwd=W, env=env)
    print("BATCH", tag, "готово", flush=True)
print("BATCH ALL DONE", flush=True)
