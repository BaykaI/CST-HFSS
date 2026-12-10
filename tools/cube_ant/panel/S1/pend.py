# -*- coding: utf-8 -*-
"""Список ожидающих вариантов в очередях q.json и qopt.json."""
import json, os, sys
from pathlib import Path
ROOT = Path(r"C:\WORK\cube_ant")
for lst in ("q.json", "qopt.json"):
    jobs = json.load(open(ROOT / lst, encoding="utf-8"))
    pend = []
    for t, P in jobs:
        d = ROOT / "runs" / t
        if (d / "metrics.json").exists() or (d / "error.txt").exists():
            continue
        cl = ROOT / "claims" / t
        pend.append(t + (" [идёт: %s]" % cl.read_text() if cl.exists() else ""))
    print(lst, len(jobs), "всего, ждут:", pend)
