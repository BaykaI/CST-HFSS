# -*- coding: utf-8 -*-
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
data = {}
for f in ("sweep2/sweep2_results.json", "sweep3/sweep3_results.json"):
    p = Path(r"C:\WORK\antenna_check\cst_run") / f
    if p.exists(): data.update(json.loads(p.read_text(encoding="utf-8")))
rows = [(k, v) for k, v in data.items() if "objective" in v]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13, 5.5))
for k, v in rows:
    res = v["resonances"]
    up = [f for f, d in res if f > 1500]
    lo = [f for f, d in res if f <= 1500]
    if up: ax1.scatter([k]*len(up), up, s=60, color="#1f5fbf")
    if lo: ax1.scatter([k]*len(lo), lo, s=60, color="#d1495b")
ax1.axhspan(1710, 1990, color="#cfe3ff", alpha=.7, lw=0)
ax1.axhspan(824, 960, color="#ffd9d9", alpha=.7, lw=0)
ax1.set_ylabel(u"Частота резонанса, МГц"); ax1.set_title(u"Куда попадают резонансы")
ax1.tick_params(axis='x', rotation=60, labelsize=8); ax1.grid(alpha=.3)
ax1.text(0.02, 1990+40, u"цель: верхняя полоса", fontsize=9, transform=ax1.get_yaxis_transform())
names = [k for k, v in rows]
ax2.bar([n+"\nниж" for n in names], [v["low"]["worst_vswr"] for k, v in rows], color="#d1495b", width=.4)
ax2.bar([n+"\nверх" for n in names], [v["high"]["worst_vswr"] for k, v in rows], color="#1f5fbf", width=.4)
ax2.axhline(2, color="#111", ls=":", lw=1.2)
ax2.text(0.02, 2.2, "КСВН = 2", fontsize=9)
ax2.set_ylabel(u"Худший КСВН в полосе"); ax2.set_title(u"Ни один вариант не подходит близко")
ax2.tick_params(axis='x', rotation=75, labelsize=6); ax2.grid(alpha=.3, axis='y')
fig.suptitle(u"Перебор по допустимой геометрии A34_W125", fontsize=13)
fig.tight_layout()
out = r"C:\WORK\antenna_check\cst_run\export\sweep_summary.png"
fig.savefig(out, dpi=140); print("saved", out)
for k, v in sorted(rows, key=lambda r: r[1]["objective"]):
    print("%-16s obj=%6.3f  low=%5.2f high=%6.2f  res=%s  %s"
          % (k, v["objective"], v["low"]["worst_vswr"], v["high"]["worst_vswr"],
             [f for f, d in v["resonances"]], v.get("params", {})))
