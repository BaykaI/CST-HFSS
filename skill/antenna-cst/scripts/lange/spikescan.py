# -*- coding: utf-8 -*-
"""Поиск одиночных ложных точек в записанных S-параметрах и чистка кэша от записей, чей файл перезаписан другим расчётом.
  python spikescan.py [clean]"""
import json
import sys
from pathlib import Path

import langelib as ll
import langemetrics as lm
import langemini as mi

n = 0
for p in sorted(ll.RES.glob("*.s4p")):
    if p.stem.endswith("_de"):
        continue
    try:
        f, S = lm.read_snp(p)
    except Exception as e:
        print("не читается", p.name, e)
        continue
    f2, S2, bad = mi.despike(f, S)
    if bad:
        n += 1
        m0, m1 = lm.metrics(f, S), lm.metrics(f2, S2)
        print("%-28s выбросы на %s ГГц: разбаланс %+.2f/%+.2f -> %+.2f/%+.2f, K %.2f -> %.2f, развязка %.1f -> %.1f"
              % (p.name, ", ".join("%.2f" % x for x in bad), m0["imb_min"], m0["imb_max"], m1["imb_min"], m1["imb_max"],
                 m0["vswr_max"], m1["vswr_max"], m0["iso_min"], m1["iso_min"]))
print("файлов с выбросами:", n)
if "clean" in sys.argv:
    k = 0
    for c in sorted(ll.CACHE.glob("*.json")):
        m = json.loads(c.read_text(encoding="utf-8"))
        pj = ll.RES / (m["tag"] + ".json")
        ok = False
        if pj.exists():
            try:
                ok = json.loads(pj.read_text(encoding="utf-8")).get("key") == m["key"]
            except Exception:
                ok = False
        if not ok:
            c.unlink()
            k += 1
            print("кэш удалён:", c.name, m["tag"])
    print("удалено записей кэша:", k)
