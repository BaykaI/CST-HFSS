# -*- coding: utf-8 -*-
"""Серия вариантов метаповерхности: msrun.py list.json [fine]   (list = [[tag, {параметры}], ...])
Уже посчитанные теги (есть metrics.json) пропускаются. Журнал runs_<имя>.log."""
import json
import os
import sys
import time
from pathlib import Path

os.environ["PATCH_KEEP_LOK"] = "1"
sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402

lst = Path(sys.argv[1])
mesh = mslib.PL.MESH_FINE if len(sys.argv) > 2 and sys.argv[2] == "fine" else mslib.PL.MESH_COARSE
jobs = json.load(open(lst, encoding="utf-8"))
LOG = mslib.ROOT / ("runs_%s.log" % lst.stem)


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


de = mslib.PL.start_de()
log("старт", lst.name, len(jobs), "вариантов, сетка", mesh)
for tag, P in jobs:
    if (mslib.ROOT / "runs" / tag / "metrics.json").exists():
        log("  пропуск", tag)
        continue
    try:
        m = mslib.run_ms(de, P, tag, mesh=mesh, log=log)
        log("  " + mslib.line(m))
    except Exception as e:
        log("  ОШИБКА", tag, repr(e)[:300])
        try:
            if not de.is_connected():
                de = mslib.PL.start_de()
        except Exception:
            de = mslib.PL.start_de()
log("конец")
