# -*- coding: utf-8 -*-
"""Ждать расчётов (не дольше 520 с за вызов) и показать строки журнала.
  python w.py тег [тег ...] [--t=520]"""
import sys
import time

sys.path.insert(0, r"C:\WORK\cube_ant")
import cubelib as L  # noqa: E402

tags = [a for a in sys.argv[1:] if not a.startswith("--")]
t = 520.0
for a in sys.argv[1:]:
    if a.startswith("--t="):
        t = min(float(a[4:]), 525.0)
t0 = time.time()
res = L.wait(tags, timeout=t, poll=10.0)
print("ждал %.1f мин, готово %d из %d" % ((time.time() - t0) / 60, len(res), len(tags)))
for k in tags:
    m = res.get(k)
    if m is None:
        print(k, "ещё нет")
    elif "error" in m:
        print(k, "ОШИБКА", m["error"][:300])
    else:
        print(L.line(m))
