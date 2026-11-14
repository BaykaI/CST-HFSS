# -*- coding: utf-8 -*-
"""График КСВН стержня ABS 14,3 ГГц: измерение ВАЦ и модель CST (стиль презентации)"""
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "Arial", "font.size": 13})
P = Path(r"C:/Users/Константин/Desktop/Антенны в продакшн/Диэлектрические/Стержень_ABS_профиль_Цукера_волновод16x8_D16_14.3ГГц/05_Измерения/ВАЦ_2026-10-09_1534/S11_RI.s1p")
fm, sm = [], []
for line in open(P, encoding="utf-8", errors="replace"):
    if line[:1] in "!#" or not line.strip():
        continue
    a = line.split()
    fm.append(float(a[0]) / 1e9); sm.append(complex(float(a[1]), float(a[2])))
fm, sm = np.array(fm), np.array(sm)
r = np.load(r"C:/WORK/rod143/runs/N2_015/res.npz")
fs, ss = r["f"], r["s11"]
vs = lambda s: (1 + np.abs(s)) / (1 - np.minimum(np.abs(s), 0.999))
fig, ax = plt.subplots(figsize=(7.2, 3.3), dpi=200)
ax.axvspan(13.9, 14.7, color="#EAF3F4")
ax.plot(fm, vs(sm), color="#1A2328", lw=1.8, label="измерение ВАЦ")
ax.plot(fs, vs(ss), color="#C9783A", lw=2.0, ls="--", label="модель CST")
ax.set_xlim(fm[0], fm[-1]); ax.set_ylim(1, 1.5)
ax.set_xlabel("Частота, ГГц"); ax.set_ylabel("КСВН"); ax.grid(alpha=.3)
ax.legend(loc="upper left", frameon=False)
ax.text(14.3, 1.44, "рабочая полоса", ha="center", color="#1B7F86")
for sp in ("top", "right"):
    ax.spines[sp].set_visible(False)
fig.tight_layout(); fig.savefig("img_s/rod_meas.png"); print("ok")
