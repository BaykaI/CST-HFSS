# -*- coding: utf-8 -*-
"""История проекта ВВ-Вивальди 7 кВ по всем расчётам runs/*: КСВН макс. в 0,5–5 ГГц и габарит по номеру расчёта.
Серии оптимизатора (Нелдер–Мид, >= 8 точек с одним префиксом) и одиночные расчёты-гипотезы (решения ИИ).
python hist_plot.py -> img_s/hist7.png, hist7_stats.json"""
import json
import os
import re
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = Path(r"C:\WORK\viv7kv\runs")
OUT = Path(r"C:\WORK\pres_claude_cst")
TEAL, COPPER, DARK, GRAY, TINT = "#1B7F86", "#C9783A", "#102A35", "#7A8C94", "#EAF3F4"
rows = []
for d in R.iterdir():
    f = d / "res.npz"
    if not (d.is_dir() and f.exists()):
        continue
    try:
        z = np.load(f)
        fr, s = z["f"], np.abs(z["s50"])
    except Exception:
        continue
    b = (fr >= 0.5) & (fr <= 5.0)
    if b.sum() < 10:
        continue
    v = (1 + s) / (1 - np.minimum(s, .999))
    P = {}
    if (d / "metrics.json").exists():
        try:
            P = json.load(open(d / "metrics.json", encoding="utf-8")).get("params") or {}
        except Exception:
            P = {}
    pre = re.split(r"_[0-9a-f]{8}$", d.name)[0]
    if P.get("xg"):
        size = max(2 * float(P["xg"]), float(P["yh"]))
    elif P.get("L"):
        size = max(float(P["L"]), float(P.get("H", 0)), float(P.get("W", 0)))
    else:
        m = re.search(r"(\d{3})", pre)
        size = float(m.group(1)) if m else np.nan
    rows.append((os.path.getmtime(f), d.name, pre, float(v[b].max()), size))
rows.sort()
pres = [r[2] for r in rows]
cnt = {p: pres.count(p) for p in set(pres)}
NM = np.array([cnt[p] >= 8 for p in pres])
n = np.arange(1, len(rows) + 1)
vm = np.array([r[3] for r in rows])
sz = np.array([r[4] for r in rows])

# этапы (по первому префиксу этапа в хронологии)
PH = [("TEM13", "1"), ("A200", "2"), ("C1slot", "3"), ("D300", "4"), ("CA1", "5"), ("J250", "6"), ("KT1", "7"),
      ("DC0", "8")]
idx = {p: pres.index(p) + 1 for p, _ in PH}
starts = [idx[p] for p, _ in PH] + [len(rows) + 1]

plt.rcParams.update({"font.family": "Arial", "font.size": 12})
fig, (a1, a2) = plt.subplots(2, 1, figsize=(8.2, 4.3), dpi=200, sharex=True,
                             gridspec_kw=dict(height_ratios=[2.3, 1], hspace=0.08))
for k, (p, lab) in enumerate(PH):
    for a in (a1, a2):
        if k % 2 == 0:
            a.axvspan(starts[k] - 0.5, starts[k + 1] - 0.5, color=TINT, lw=0)
    a1.text(0.5 * (starts[k] + starts[k + 1]), 3.86, lab, ha="center", va="center", fontsize=12, weight="bold", color=DARK,
            bbox=dict(boxstyle="circle,pad=0.25", fc="white", ec=DARK, lw=0.8))
vc = np.minimum(vm, 3.7)
cl = vm > 3.7
a1.scatter(n[NM & ~cl], vc[NM & ~cl], s=7, color=TEAL, lw=0, label="оптимизатор (Нелдер–Мид), %d расчётов" % NM.sum(), zorder=3)
a1.scatter(n[cl], vc[cl], s=12, color=GRAY, marker="^", lw=0, zorder=2, label="КСВН > 3,7 (за шкалой)")
a1.scatter(n[~NM & ~cl], vc[~NM & ~cl], s=26, color=COPPER, marker="D", lw=0.4, ec="white",
           label="одиночные расчёты-гипотезы ИИ, %d" % (~NM).sum(), zorder=4)
a1.axhline(2.0, color=GRAY, lw=0.8, ls="--")
a1.set_ylim(1.3, 4.0)
a1.set_yticks([1.5, 2.0, 2.5, 3.0, 3.5])
a1.set_yticklabels(["1,5", "2,0", "2,5", "3,0", "3,5"])
a1.set_ylabel("КСВН макс.\n0,5–5 ГГц")
a1.legend(loc="upper right", bbox_to_anchor=(1.0, 0.93), frameon=True, fontsize=9.5, framealpha=0.95, edgecolor="none")
a1.grid(axis="y", alpha=0.25)
best = []                                              # лучшие точки этапов
for k in range(len(PH)):
    sel = (n >= starts[k]) & (n < starts[k + 1])
    ok = np.array([not (r[1].startswith("HV_") or r[1].startswith("CB")) for r in rows])
    i = np.argmin(np.where(sel & ok, vm, 9))
    best.append(dict(phase=PH[k][1], n0=int(starts[k]), n1=int(starts[k + 1] - 1), best=round(float(vm[i]), 2),
                     size=float(sz[i]), tag=rows[i][1], nm=int((sel & NM).sum()), single=int((sel & ~NM).sum())))
    if k == 0:                                         # этап 1 узкий - подпись налезает на этап 2
        continue
    a1.annotate(("%.2f" % vm[i]).replace(".", ",") + "\n%.0f мм" % sz[i], (max(48.0, 0.5 * (starts[k] + starts[k + 1])), 1.33),
                ha="center", va="bottom", fontsize=8.5, color=DARK, weight="bold")
a2.scatter(n, sz, s=5, color=GRAY, lw=0)
a2.set_ylabel("габарит, мм")
a2.set_ylim(100, 520)
a2.set_yticks([150, 250, 350, 450])
a2.grid(axis="y", alpha=0.25)
a2.set_xlabel("номер расчёта CST по времени, 14.10–17.10.2026")
a2.set_xlim(0, len(rows) + 1)
for a in (a1, a2):
    for sp in ("top", "right"):
        a.spines[sp].set_visible(False)
fig.subplots_adjust(left=0.105, right=0.99, top=0.965, bottom=0.12)
fig.savefig(OUT / "img_s" / "hist7.png")
st = dict(total=len(rows), nm=int(NM.sum()), single=int((~NM).sum()), phases=best)
(OUT / "hist7_stats.json").write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(st, ensure_ascii=False))
