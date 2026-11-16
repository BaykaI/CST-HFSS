# -*- coding: utf-8 -*-
"""Серия вариантов ячейки в одном своём CST: scan.py list.json   (list = [[tag, {параметры}], ...])
Лог - scan_<имя списка>.log; уже посчитанные теги (есть metrics.json) пропускаются."""
import json
import sys
import time
from pathlib import Path

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402

lst = Path(sys.argv[1])
jobs = json.load(open(lst, encoding="utf-8"))
LOG = cell.ROOT / ("scan_%s.log" % lst.stem)


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


de = cell.start_de()
log("старт", lst.name, len(jobs), "вариантов")
for i, (tag, P) in enumerate(jobs):
    if (cell.ROOT / "runs" / tag / "metrics.json").exists():
        log("  пропуск", tag)
        continue
    try:
        cell.run(de, P, tag, mesh=P.pop("mesh", "fd") if "mesh" in P else "fd", log=log)
        log("готово %d/%d" % (i + 1, len(jobs)))
    except Exception as e:
        log("  ОШИБКА", tag, repr(e)[:300])
        try:
            if not de.is_connected():
                de = cell.start_de()
        except Exception:
            de = cell.start_de()
log("конец")
