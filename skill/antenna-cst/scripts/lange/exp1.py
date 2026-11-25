# -*- coding: utf-8 -*-
"""Разведка: влияние вида перемычки и длины на исходной геометрии синтеза (сетка fd). Список вариантов в argv[1] (json)."""
import json
import sys
import traceback

import langelib as ll

JOBS = json.loads(open(sys.argv[1], encoding="utf-8").read())
mesh = sys.argv[2] if len(sys.argv) > 2 else "fd"
de = ll.start_de()
for tag, P in JOBS:
    try:
        if P.pop('_autofdx', True) and "fdx" not in P:
            P['fdx'] = ll.auto_fdx(P)
        ll.run(de, P, tag, mesh=P.pop("_mesh", mesh), keep=bool(P.pop("_keep", False)))
    except Exception:
        traceback.print_exc()
        try:
            de.close()
        except Exception:
            pass
        de = ll.start_de()
