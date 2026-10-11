# -*- coding: utf-8 -*-
"""Тройник на 14,3 ГГц: исправление zV + центральный ступенчатый штырь.

1) zV (длина центральной секции) при подобии была укорочена до 33,09 и в поиске
   не варьировалась; возврат к 34,4 сразу даёт Е-плечо 1,173 -> 1,159.
2) Центральный ступенчатый штырь под осью Е-плеча (вариант "cone") - аналог
   ступенчатого конуса широкополосных двойных тройников.
Поиск по образцу по всем параметрам (включая zV и штырь), цель <= 1,14,
счёт - гибрид dcps2 (кластер по одной точке + локально)."""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\tee5")
import t5
import ps143
import dcps2

W = Path(r"C:\WORK\tee5")
CONE = ["xc", "rc1", "dh1", "rc2", "dh2"]
BEST = json.loads((W / "ps143" / "state.json").read_text(encoding="utf-8"))["cur"]

t5.SRC = W / "tee143_cone.cst"
t5.BASE = dict(Lg=10, xV3="xV", f_min=13.3, f_max=15.3)
dcps2.GEOM = dcps2.GEOM + CONE
dcps2.ROOT = W / "cone_fe"

# аргументы: папка состояния (по умолчанию ps143c) и цель по КСВН (по умолчанию 1,14)
ps143.STATE = W / (sys.argv[1] if len(sys.argv) > 1 else "ps143c") / "state.json"
ps143.STATE.parent.mkdir(exist_ok=True)
ps143.START = dict(BEST, zV=34.4, xc=8.0, rc1=0.8, dh1=0.8, rc2=0.5, dh2=0.8)
ps143.STEP = dict(ps143.STEP, zV=0.2, xc=0.5, rc1=0.2, dh1=0.3, rc2=0.15, dh2=0.3)
ps143.BOUNDS = dict(ps143.BOUNDS, zV=(30, 34.4), xc=(3, 13.5), rc1=(0.2, 3), dh1=(0.2, 6),
                    rc2=(0.1, 3), dh2=(0.1, 6))
base_feasible = ps143.feasible


def feasible(p):
    why = base_feasible(p)
    if why:
        return why
    if p["xc"] - p["rc1"] < p["x2"] + 0.2 or p["xc"] + p["rc1"] > p["xV"] - 0.2:
        return "штырь задевает брусок или стенку"
    if abs(p["xc"] - p["x1"]) < p["rc1"] + p["r1"] + 0.2:
        return "штырь задевает штырь Н-плеча"
    if (8 - p["yV"]) / 2 + p["dh1"] + p["dh2"] > 4 + 17.5 - 1.0:
        return "штырь у фланца Е-плеча"
    return None


ps143.feasible = feasible
ps143.GOAL = float(sys.argv[2]) if len(sys.argv) > 2 else 1.14
ps143.evaluate = dcps2.evaluate
ps143.pool_worker = dcps2.any_worker
ps143.NWORK = dcps2.NFE + dcps2.NLOC

if __name__ == "__main__":
    import time
    try:
        ps143.main(40)
    finally:
        for _ in range(ps143.NWORK):
            dcps2.jobs.put(None)
        time.sleep(40)
