# -*- coding: utf-8 -*-
"""Пакетный расчёт списка вариантов в одном своём экземпляре CST.

  scan.py <метка> <задания.json> [mesh=coarse]
задания.json - список словарей параметров (каждый дополняется базой core.P0 и полем "_base" из файла).
Результаты дописываются в <метка>.jsonl (параметры + метрики)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core

tag, jobf = sys.argv[1], Path(sys.argv[2])
kw = dict(a.split("=", 1) for a in sys.argv[3:])
mesh = kw.get("mesh", "coarse")
jobs = json.loads(jobf.read_text(encoding="utf-8"))
base = jobs.get("base", {}) if isinstance(jobs, dict) else {}
lst = jobs["jobs"] if isinstance(jobs, dict) else jobs
out = core.W / (tag + ".jsonl")
M = core.Model(tag, mesh, dict(base))
for i, j in enumerate(lst):
    P = dict(core.P0)
    P.update(base)
    P.update(j)
    m = M.evaluate(P, save_npz=(core.W / "work" / ("%s_%03d.npz" % (tag, i))) if kw.get("npz") else None)
    c = core.cost(m)
    core.log("%3d %s -> %s  цель %.3f" % (i, " ".join("%s=%g" % (k, v) for k, v in j.items()), core.brief(m), c),
             M.logf)
    try:
        f, s = M.s11()
        # грубая картина S11 на широкой полосе для понимания резонансов
        sel = np.arange(0, len(f), max(1, len(f) // 110))
        wide = [[round(float(f[k]), 4), round(float(s[k].real), 4), round(float(s[k].imag), 4)] for k in sel]
    except Exception:
        wide = None
    with open(out, "a", encoding="utf-8") as fh:
        fh.write(json.dumps(dict(i=i, job=j, P=P, m=m, cost=c, wide=wide), default=str) + "\n")
M.close()
core.log("DONE", M.logf)
