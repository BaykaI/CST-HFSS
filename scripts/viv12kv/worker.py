# -*- coding: utf-8 -*-
"""Рабочий: берёт задания (tag, P) из jobs.json с индексом i % n == idx, считает их в своём экземпляре CST."""
import json
import sys
import time
import traceback
from pathlib import Path
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V

jobs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
idx, n = int(sys.argv[2]), int(sys.argv[3])
mine = [j for i, j in enumerate(jobs) if i % n == idx]
de = V.start_de()
print("рабочий %d: заданий %d, pid DE %s" % (idx, len(mine), de.pid() if hasattr(de, "pid") else "?"), flush=True)
try:
    for j in mine:
        tag, P = j["tag"], j.get("P", {})
        t0 = time.time()
        if (V.ROOT / "runs" / tag / "metrics.json").exists() and not j.get("force"):
            print("пропуск %s (уже есть)" % tag, flush=True)
            continue
        try:
            m = V.run_design(de, P, tag)
            print("%s  КСВН max %.2f (%.2f ГГц) ср %.2f <=2: %.0f%%  Gmin %.1f  %.1f мин" %
                  (tag, m["vswr_max"], m["f_at_max"], m["vswr_mean"], 100 * m["frac_le2"], m.get("Gmin_band", float("nan")),
                   (time.time() - t0) / 60), flush=True)
        except Exception:
            print("ОШИБКА %s:\n%s" % (tag, traceback.format_exc()), flush=True)
            try:
                if not de.is_connected():
                    de = V.start_de()
            except Exception:
                de = V.start_de()
finally:
    try:
        de.close()
    except Exception:
        pass
print("рабочий %d: готово" % idx, flush=True)
