# -*- coding: utf-8 -*-
"""Список расчётов второго этапа (производственная модель без площадок штыря, влияние, допуски, проверки).
  mk_cases2.py <tanD|kappa>  -> cases2.json"""
import json
import sys

fr4 = sys.argv[1] if len(sys.argv) > 1 else "kappa"
base = {"lossy": True, "t": 0.035}
if fr4 == "kappa":
    base["fr4"] = "kappa"
prod = dict(base, standoffs="nylon", smapads=True)
P2 = ["4", "h1+2.5"]
cases = [
    ["prod_ff", dict(prod, ff=True)],
    ["smapads", dict(base, smapads=True)],
    ["so_nylon", dict(base, standoffs="nylon")],
    ["so_metal", dict(base, standoffs="metal")],
    ["orig_port2", {"ff": True, "port": P2}],
    ["tol_e42", dict(prod, params={"eps": 4.2})],
    ["tol_e47", dict(prod, params={"eps": 4.7})],
    ["tol_h2m", dict(prod, params={"h2": 2.9})],
    ["tol_h2p", dict(prod, params={"h2": 3.1})],
    ["tol_h1m", dict(prod, params={"h1": 0.9})],
    ["tol_h1p", dict(prod, params={"h1": 1.1})],
    ["tol_h3m", dict(prod, params={"h3": 0.9})],
    ["tol_h3p", dict(prod, params={"h3": 1.1})],
    ["prod_fine", dict(prod, fine=True)],
    ["orig_fine", {"fine": True}],
    ["prod_port2", dict(prod, port=P2)],
]
if fr4 == "kappa":
    cases.insert(1, ["lossy_t035k", dict(base)])
json.dump(cases, open(r"C:\WORK\prod\patch50\cases2.json", "w", encoding="utf-8"), indent=1)
print(len(cases), "расчётов")
