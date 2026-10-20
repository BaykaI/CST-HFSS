# -*- coding: utf-8 -*-
import sys
import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
sys.path.insert(0, r"C:\Users\koste\HFSS\reshetca2_review")
from metrics import metrics
ru = lambda s: s.replace(".", ",")
C = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)))
P = [("p20_d8_tubes_closed_m12", "исходный «плюс» 20, d 8\n(порты и щель исправлены)", (8, -16), "#555"),
     ("p20_d7p8", "плюс, d 7,8", (-60, -12), "#888"), ("p20_d8p5", "плюс, d 8,5", (8, -4), "#888"),
     ("p20_d9p0", "плюс, d 9", (8, -4), "#888"), ("p20_d10p0", "плюс, d 10\n(УБЛ −11 на 35 ГГц)", (-30, 10), "#888"),
     ("g16_d9_E1", "4×4 (16), d 9", (8, -10), "#1f5fbf"), ("g21_d8_E1", "5×5 без углов (21), d 8", (8, -12), "#1f5fbf"),
     ("g25_d8_E1", "5×5 (25), d 8", (8, -10), "#2e9e5b"), ("g25_d8_E1_L40", "5×5, d 8, стержень 40 мм", (-150, 4), "#2e9e5b"),
     ("g21_d9p0", "21, d 9", (8, -4), "#1f5fbf"), ("g25_d9p0", "25, d 9", (-46, 6), "#2e9e5b"),
     ("g32_d8_E1", "6×6 без углов (32), d 8", (8, -10), "#c0392b"), ("g32_d9p0", "32, d 9", (8, -4), "#c0392b")]
fig, ax = plt.subplots(figsize=(10.5, 6.5))
for n, lab, off, col in P:
    o = metrics(n); A = o["footprint"][0] * o["footprint"][1] / 100
    D = np.mean([o["ff"][f]["Dco0"] for f in ("33", "34", "35")])
    ax.plot(A, D, "o" if n.startswith("p20") else "s", ms=8, color=col)
    ax.annotate(lab, (A, D), textcoords="offset points", xytext=off, fontsize=8)
Aa = np.linspace(8, 36, 50); lam = 299.792458 / 34
ax.plot(Aa, 10 * np.log10(4 * np.pi * Aa * 100 / lam ** 2), "k:", lw=1, label="предел 4πS/λ² по габариту (34 ГГц)")
ax.set_xlabel("Габарит раскрыва, см²"); ax.set_ylabel("КНД, дБи (среднее 33; 34; 35 ГГц, ко-пол.)")
ax.grid(alpha=0.3); ax.xaxis.set_major_formatter(C); ax.yaxis.set_major_formatter(C); ax.legend(fontsize=8, frameon=False, loc="upper left")
ax.set_title("Габарит и направленность вариантов (CST, сетка 12 на λ, ABS tgδ 0,0055)\nкружки — «плюс», квадраты — заполненный раскрыв", fontsize=10)
fig.tight_layout(); fig.savefig(r"C:\Users\koste\HFSS\reshetca2_review\итог\Габарит_КНД.png", dpi=125)
