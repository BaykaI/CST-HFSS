# -*- coding: utf-8 -*-
import json, sys
sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool
from grid_hat import score
B = json.load(open(gl.ROOT / "base_lmD19.json", encoding="utf-8"))
des = [("ab_t15", dict(B, t_sub=1.5)), ("ab_t20", dict(B, t_sub=2.0))]
res = Pool(2).run(des, timeout=7200)
for t, _ in des:
    if res[t].get("ok"):
        J, v8, v3 = score(t); print("%s J=%.3f B8 %.2f B3 %.2f" % (t, J, v8, v3), flush=True)
    else:
        print(t, "ОТКАЗ", res[t])
print("DONE")
