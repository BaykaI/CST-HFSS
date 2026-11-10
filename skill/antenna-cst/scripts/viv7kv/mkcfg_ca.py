# -*- coding: utf-8 -*-
"""Выбор лучшего расчёта комбинированной антенны (по цели optca) и запись конфигурации оптимизации ca2.
python mkcfg_ca.py <out.json> <maxev> '<json: изменения base>' tag1 tag2 ...   -> печатает лучший tag"""
import json
import sys
from pathlib import Path

import numpy as np

D = Path(r"C:\WORK\viv7kv")
out, maxev, over = sys.argv[1], int(sys.argv[2]), json.loads(sys.argv[3])
best = None
for tag in sys.argv[4:]:
    rd = D / "runs" / tag
    if not (rd / "p7.json").exists():
        continue
    z = np.load(rd / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    sel = (f >= 0.5) & (f <= 5.0)
    rE = json.load(open(rd / "p7.json", encoding="utf-8"))["rE_pk_90_90"] / 1e3
    J = v[sel].max() + 0.5 * v[sel].mean() + 2 * np.mean(np.maximum(0, v[sel] - 2.0)) - 0.2 * rE
    if best is None or J < best[0]:
        best = (J, tag)
P = json.loads((D / (best[1] + ".json")).read_text(encoding="utf-8"))
P.update(over)
keys = ["g", "Z2", "ph", "Gm", "Wl", "H", "W"] + (["Lpe"] if float(P.get("pe", 0)) > 0 else [])
X0 = {k: P[k] for k in keys}
cfg = dict(script="ca2.py", base=P, X0=X0, maxev=maxev, target=2.0, wE=0.2)
Path(out).write_text(json.dumps(cfg, ensure_ascii=False, indent=0), encoding="utf-8")
print(best[1])
