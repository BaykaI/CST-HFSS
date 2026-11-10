# -*- coding: utf-8 -*-
"""Сравнение размеров: контуры вариантов в плане (наложение) + КСВН + таблица.
python size_compare.py out.png tag1:подпись tag2:подпись ..."""
import json
import sys
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams["font.family"] = ["Arial", "DejaVu Sans"]
D = Path(__file__).parent
RUNS = Path(r"C:\WORK\viv7kv\runs")
out = Path(sys.argv[1])
items = [a.split(":", 1) for a in sys.argv[2:]]
COLS = ["#7f8c8d", "#2e86c1", "#c0392b", "#27ae60", "#8e44ad"]
fig = plt.figure(figsize=(16, 9.4), dpi=110)
ax = fig.add_axes([0.03, 0.08, 0.40, 0.80])
ax2 = fig.add_axes([0.50, 0.42, 0.47, 0.46])
rows = []
for k, (tag, lab) in enumerate(items):
    G = json.load(open(D / ("geom_%s.json" % tag), encoding="utf-8"))
    c = COLS[k % len(COLS)]
    a = np.array(G["armR"])
    fr = np.array(G["frameR"] + [G["frameR"][0]])
    for sx in (1, -1):
        ax.plot(sx * a[:, 0], a[:, 1], color=c, lw=1.6, label=lab if sx > 0 else None)
        ax.plot(sx * fr[:, 0], fr[:, 1], color=c, lw=1.0)
    z = np.load(RUNS / tag / "res.npz")
    f, s = z["f"], np.abs(z["s50"])
    v = (1 + s) / (1 - np.minimum(s, .999))
    ax2.plot(f, v, color=c, lw=1.5, label=lab)
    sp = D / ("summary_%s.json" % tag)
    S = json.load(open(sp, encoding="utf-8")) if sp.exists() else {}
    W = 2 * np.abs(a[:, 0]).max()
    H = a[:, 1].max() - min(fr[:, 1].min(), 0)
    rows.append((lab, W, H, S.get("vswr_max"), S.get("vswr_mean"), S.get("eta_min"), S.get("rE_kV"), S.get("air"),
                 S.get("pe")))
ax.set_aspect("equal")
ax.grid(alpha=0.25)
ax.legend(fontsize=10, loc="lower center")
ax.set_title("Контуры металла в плане (наложение), мм", fontsize=13)
ax2.set_xlim(0.5, 5.0)
ax2.set_ylim(1, 2.6)
ax2.axhline(2.0, color="#c0392b", lw=0.8, ls="--")
ax2.axhline(1.5, color="#27ae60", lw=0.8, ls="--")
ax2.axvspan(0.5, 5.0, color="#27ae60", alpha=0.04)
ax2.set_xlabel("f, ГГц")
ax2.set_ylabel("КСВН (вход 50 Ом, с кабелем и балуном)")
ax2.grid(alpha=0.3)
ax2.legend(fontsize=10)
fc = lambda x, n=2: ("—" if x is None else ("%%.%df" % n % x).replace(".", ","))
hdr = ["вариант", "габарит", "КСВН max", "сред.", "η ≥", "rE, кВ", "возд.*", "ПЭ*"]
x0s = [0.50, 0.70, 0.785, 0.845, 0.905, 0.96]
tab = fig.add_axes([0.50, 0.04, 0.47, 0.32])
tab.axis("off")
cells = [[r[0], "%.0f×%.0f" % (r[1], r[2]), fc(r[3]), fc(r[4]), fc(r[5]), fc(r[6], 1), fc(r[7]), fc(r[8])] for r in rows]
t = tab.table(cellText=cells, colLabels=hdr, loc="upper center", cellLoc="center",
              colWidths=[0.30, 0.12, 0.09, 0.09, 0.11, 0.07, 0.11, 0.09])
t.auto_set_font_size(False)
t.set_fontsize(10)
t.scale(1, 1.8)
for (i, j), cl in t.get_celld().items():
    if i == 0:
        cl.set_text_props(weight="bold")
        cl.set_facecolor("#eef1f4")
fig.text(0.015, 0.975, "Борьба за размер: варианты 220 → 200 → 180 мм", fontsize=22, weight="bold", color="#1d2733",
         va="top")
fig.text(0.015, 0.925, "Расчёт CST: полная облегчённая модель (кабель RG-213, балун, вкладыш с языком, канты), импульс "
         "PPM0731 7 кВ; развязка по постоянному току во всех вариантах кроме первого", fontsize=11.5, color="#5b6675",
         va="top")
fig.text(0.50, 0.035, "* поле при импульсе 7 кВ, кВ/мм (нормы: воздух ≤ 2…3, ПЭ ≤ 15); η — КПД с учётом рассогласования", fontsize=10, color="#5b6675")
fig.savefig(out, dpi=110)
print(out)
for r in rows:
    print(r)
