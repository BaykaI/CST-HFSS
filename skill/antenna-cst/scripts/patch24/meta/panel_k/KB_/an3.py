# -*- coding: utf-8 -*-
import json, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
from an1 import T, line, bstr
# наибольшая разность фаз по частоте и частота, где отношение амплитуд = 1 (центр КП)
out = []
for r in T:
    ff = np.array(r["ffq"]); R = np.array(r["Rall"])
    if len(ff) < 5 or r["tag"].startswith("TOL"): continue
    sel = (ff >= 2.3) & (ff <= 2.6)
    if sel.sum() < 4: continue
    i = int(np.argmax(np.where(sel, R[:, 1], -999)))
    # частота rat=1
    lr = np.log(R[:, 0]); f1 = None
    for k in range(len(ff) - 1):
        if lr[k] < 0 <= lr[k + 1] and 2.25 <= ff[k] <= 2.65:
            f1 = ff[k] + (ff[k + 1] - ff[k]) * (-lr[k]) / (lr[k + 1] - lr[k]); break
    ph1 = float(np.interp(f1, ff, R[:, 1])) if f1 else float("nan")
    # наклон ln(rat) на 100 МГц около f1
    sl = float((np.interp((f1 or 2.45) + 0.05, ff, lr) - np.interp((f1 or 2.45) - 0.05, ff, lr)))
    r["phmax"] = float(R[i, 1]); r["fphmax"] = float(ff[i]); r["f1"] = f1; r["ph1"] = ph1; r["sl"] = sl
    out.append(r)
json.dump(out, open(r"C:\WORK\patch24\meta\panel_k\KB_\table2.json", "w", encoding="utf-8"), ensure_ascii=False)
if __name__ == "__main__":
    key = sys.argv[1]; n = int(sys.argv[2]); flt = sys.argv[3] if len(sys.argv) > 3 else "all"
    R = out
    if flt == "low": R = [r for r in out if r["nb"] >= 1 and all(b["gm"] < 13 for b in r["boards"])]
    for r in sorted(R, key=lambda r: -(r.get(key) if r.get(key) == r.get(key) and r.get(key) is not None else -1e9))[:n]:
        print("phmax %4.0f@%.3f f1 %s ph1 %4.0f sl %.2f | %s" % (r["phmax"], r["fphmax"], ("%.3f" % r["f1"]) if r["f1"] else "  -  ", r["ph1"], r["sl"], line(r)[:240]))
