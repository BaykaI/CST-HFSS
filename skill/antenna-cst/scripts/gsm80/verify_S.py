# -*- coding: utf-8 -*-
"""Проверка лучшей точки S-диполя на более мелкой сетке."""
import json, sys
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool
from grid_hat import score
B = json.load(open(gl.ROOT / "runs" / "lmE_042" / "metrics.json", encoding="utf-8"))["params"]
json.dump(B, open(gl.ROOT / "best_S100x60.json", "w"), indent=1)
des = [("vS_m32", dict(B, mesh_nwl=32.0, mesh_nbox=26.0)), ("vS_m40", dict(B, mesh_nwl=40.0, mesh_nbox=32.0))]
res = Pool(2).run(des, timeout=10800)
for t, _ in des:
    if res[t].get("ok"):
        J, v8, v3 = score(t); print("%s J=%.3f B8 %.2f B3 %.2f" % (t, J, v8, v3), flush=True)
    else:
        print(t, "ОТКАЗ", res[t])
print("DONE")
