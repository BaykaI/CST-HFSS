# -*- coding: utf-8 -*-
"""Допуски лучшей точки ветки F1 в FD: построение вариантов (по одному отклонению на расчёт), сборка, цепочка FD,
таблица чувствительностей.
  et  - подтрав 0,05 по всем кромкам меди (etchP.etch_P: медь меньше на 0,05, зазоры шире на 0,1);
  e43, e47 - eps всех FR4 4,3 и 4,7;
  t69, t84 - платы шляпы и диска 0,69 и 0,84 (зазоры между платами задаёт кондуктор);
  g1p, g1m - зазор шляпы над медью земли +-0,2; g2p, g2m - зазор диска над медью шляпы +-0,2;
  jm, jp - кольцо перемычки r_jr -+0,03 (окно ёмкости перемычки, проверка дробно-линейной модели).
  python -B f1tol.py build тег префикс [only=a,b]     словари P -> jobs_tol.json (и печать)
  python -B f1tol.py table тег префикс                 K_стU по расчётам допусков"""
import copy
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
sys.path.insert(0, r"C:\WORK\cube_ant\устойчивость")
import cubelib as L  # noqa: E402
import etchP  # noqa: E402
import f1gen as G1  # noqa: E402
import fdlib as F  # noqa: E402

F1 = Path(r"C:\WORK\cube_ant\panel\F1")
VARS = [
    ("et", "etch", 0.05, "подтрав 0,05 по всем кромкам меди"),
    ("e43", "eps", 4.3, "eps 4,3"),
    ("e47", "eps", 4.7, "eps 4,7"),
    ("t69", "t", 0.69, "платы шляпы и диска 0,69"),
    ("t84", "t", 0.84, "платы шляпы и диска 0,84"),
    ("g1p", "dg1", 0.2, "зазор шляпы +0,2"),
    ("g1m", "dg1", -0.2, "зазор шляпы -0,2"),
    ("g2p", "dg2", 0.2, "зазор диска +0,2"),
    ("g2m", "dg2", -0.2, "зазор диска -0,2"),
    ("jm", "r_jr", -0.03, "кольцо перемычки -0,03"),
    ("jp", "r_jr", 0.03, "кольцо перемычки +0,03"),
]


def p_of(tag):
    m = json.load(open(F.RUNS / tag / "metrics.json", encoding="utf-8"))
    return [float(v) for v in m["params"]["x_p"]]


def jobs_for(tag, prefix, only=None):
    p = p_of(tag)
    out = []
    for suf, kind, val, desc in VARS:
        if only and suf not in only:
            continue
        d = "F1 допуск %s: %s" % (tag, desc)
        if kind == "etch":
            P0, kw = G1.make(p, desc=d)
            P = etchP.etch_P(P0, val)
        elif kind == "eps":
            P, kw = G1.make(p, desc=d, eps=val)
        elif kind == "t":
            P, kw = G1.make(p, desc=d, t_hb=val, t_db=val)
        elif kind in ("dg1", "dg2"):
            P, kw = G1.make(p, desc=d, **{kind: val})
        elif kind == "r_jr":
            q = list(p)
            q[3] = round(q[3] + val, 4)
            P, kw = G1.make(q, desc=d)
        P["x_tol"] = suf
        P["dry"] = 1
        out.append(["%s_%s" % (prefix, suf), P])
    return out


def table(tag, prefix):
    base = tag + "_fd"
    Z0 = F.zg(base)
    b0 = F.bands(Z0)
    print("номинал %s: %s" % (base, F.fmt(b0)))
    rows = []
    for suf, kind, val, desc in VARS:
        nm = "%s_%s_fd" % (prefix, suf)
        if not (F.FD / nm / "res.npz").exists():
            continue
        b = F.bands(F.zg(nm))
        rows.append((suf, desc, b))
        print("%-4s %-36s %s" % (suf, desc, F.fmt(b)))
    return b0, rows


if __name__ == "__main__":
    cmd, tag, prefix = sys.argv[1], sys.argv[2], sys.argv[3]
    only = None
    for a in sys.argv[4:]:
        if a.startswith("only="):
            only = a[5:].split(",")
    if cmd == "build":
        jobs = jobs_for(tag, prefix, only)
        for t, P in jobs:
            Q, mesh, ffl, warn, geo = L.prepare(P)
            print(t, P["_H"], warn, P["desc"])
        fn = F1 / "jobs_tol.json"
        old = json.load(open(fn, encoding="utf-8")) if fn.exists() else []
        have = {t for t, _ in old}
        old += [j for j in jobs if j[0] not in have]
        fn.write_text(json.dumps(old, ensure_ascii=False), encoding="utf-8")
        (F1 / "fd_tol.json").write_text(json.dumps([[t, []] for t, _ in jobs]), encoding="utf-8")
    elif cmd == "table":
        table(tag, prefix)
