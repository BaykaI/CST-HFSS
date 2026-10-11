# -*- coding: utf-8 -*-
"""Проверка ошибки: zV (длина центральной секции) при подобии укорочена до 33,09
и в поиске не варьировалась, хотя на 14,0 ГГц выяснено, что zV укорачивать нельзя.
Лучшая точка ps143 с zV = 33,09 ... 34,4 (+ сдвиг частоты секцией через xV)."""
import json
import sys
import threading
from pathlib import Path

sys.path.insert(0, r"C:\WORK\tee5")
import t5
import ps143
import dcps2

W = Path(r"C:\WORK\tee5")
BEST = json.loads((W / "ps143" / "state.json").read_text(encoding="utf-8"))["cur"]
dcps2.ROOT = W / "zv_fe"
t5.MESH_STEPS = 20
t5.BAND = (13.9, 14.7)

pts = []
for zv in (33.0928, 33.6, 34.0, 34.4):
    for dxv in (0.0, -0.15, 0.15):
        p = dict(BEST, zV=zv)
        p["xV"] = round(BEST["xV"] + dxv, 4)
        pts.append(("zV%.2f_xV%+.2f" % (zv, dxv), p))

th = [threading.Thread(target=dcps2.any_worker, args=(i,), daemon=True)
      for i in range(dcps2.NFE + dcps2.NLOC)]
for t in th:
    t.start()
try:
    res = dcps2.evaluate(pts)
    for k, p in pts:
        print("  %-18s %s" % (k, ps143.fmt(res[k])), flush=True)
    (W / "zvtest.json").write_text(json.dumps({k: res[k] for k, _ in pts}, indent=1), encoding="utf-8")
finally:
    import time
    for _ in th:
        dcps2.jobs.put(None)
    time.sleep(40)
