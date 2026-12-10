# -*- coding: utf-8 -*-
"""Состояние очередей q.json и qopt.json: ждущие (не посчитаны и не захвачены) и идущие (захвачены, без результата).
  python -B qstat.py [приставка]"""
import json
import sys
from pathlib import Path

ROOT = Path(r"C:\WORK\cube_ant")
pre = sys.argv[1] if len(sys.argv) > 1 else ""
for lst in ("q.json", "qopt.json"):
    jobs = json.load(open(ROOT / lst, encoding="utf-8"))
    wait, run = [], []
    for tag, P in jobs:
        d = ROOT / "runs" / tag
        if (d / "metrics.json").exists() or (d / "error.txt").exists():
            continue
        c = ROOT / "claims" / tag
        (run if c.exists() else wait).append(tag + (" (dry)" if P.get("dry") else ""))
    print("%s: всего %d, идут %d: %s | ждут %d: %s" % (lst, len(jobs), len(run), run, len(wait),
                                                    [t for t in wait if t.startswith(pre)] if pre else wait))
