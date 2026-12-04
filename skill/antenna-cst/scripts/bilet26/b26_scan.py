# -*- coding: utf-8 -*-
"""Перебор вариантов: base json + список изменений; для каждого K_стU в полосе с оптимальной Cs.
  b26_scan.py name base_json changes_json   (python 3.12) -> scan/<name>.jsonl, S11 в res/<name>_<i>"""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b26_hfss as B  # noqa: E402
from b26_opt import score  # noqa: E402

J = lambda a: json.load(open(a[1:], encoding="utf-8")) if a.startswith("@") else json.loads(a)
name, base, changes = sys.argv[1], J(sys.argv[2]), J(sys.argv[3])
os.makedirs(os.path.join(B.ROOT, "scan"), exist_ok=True)
logp = os.path.join(B.ROOT, "scan", name + ".jsonl")
h = B.connect()
for i, ch in enumerate(changes):
    x = dict(base); x.update(ch)
    for k, v in x.items():
        h[k] = v if isinstance(v, str) else "%.3fmm" % v
    t0 = time.time()
    res = None
    for att in range(3):
        try:
            h.analyze_setup("Setup1", cores=4, tasks=1, use_auto_settings=False, blocking=False)
            time.sleep(5)
            while h.are_there_simulations_running:
                if time.time() - t0 > 900:
                    h.stop_simulations(); raise RuntimeError("тайм-аут")
                time.sleep(3)
            f, s = B.s11(h)
            res = score(f, s, float(h.get_evaluated_value("Lc")) * 1e3)
            break
        except Exception as e:                          # noqa: BLE001
            print("ERR", e, flush=True); time.sleep(20)
    if res is None:
        continue
    d = os.path.join(B.ROOT, "res", "%s_%d" % (name, i)); os.makedirs(d, exist_ok=True)
    json.dump({"f": f.tolist(), "re": s.real.tolist(), "im": s.imag.tolist(), "x": x}, open(os.path.join(d, "s11.json"), "w"))
    rec = {"i": i, "ch": ch, "J": res[0], "vmax": res[2], "C_pF": None if res[1] is None else res[1] * 1e12,
           "dt": round(time.time() - t0)}
    open(logp, "a", encoding="utf-8").write(json.dumps(rec, ensure_ascii=False) + "\n")
    print("SCAN %d %s Kmax %.3f C %s (%d c)" % (i, ch, res[2], "-" if res[1] is None else "%.2f" % (res[1] * 1e12),
                                                rec["dt"]), flush=True)
h.release_desktop(close_projects=False, close_desktop=False)
print("SCAN DONE", flush=True)
