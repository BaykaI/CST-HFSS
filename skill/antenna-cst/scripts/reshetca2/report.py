# -*- coding: utf-8 -*-
"""Сводка вариантов: таблица (CSV), график «габарит – КНД», КСВН и сечения ДН выбранных.
  python report.py <out_prefix> name1 name2 ...   (первые три - для детальных графиков: --show a,b,c)"""
import csv
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

sys.path.insert(0, r"C:\Users\koste\HFSS\reshetca2_review")
from metrics import metrics, vs_stats  # noqa: E402

ru = lambda s: s.replace(".", ",")
C = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)))
pref = sys.argv[1]
show = []
names = []
for a in sys.argv[2:]:
    if a.startswith("--show="):
        show = a[7:].split(",")
    else:
        names.append(a)
LBL = {"p20_d8_tubes_closed_m12": "исходный «плюс» 20, d 8 (исправлен)", "g21_d8_E1": "5×5 без углов (21), d 8, нов. элемент",
       "g25_d8_E1": "5×5 (25), d 8, нов. элемент", "g32_d8_E1": "6×6 без углов (32), d 8, нов. элемент", "g16_d9_E1": "4×4 (16), d 9, нов. элемент"}
M = {n: metrics(n) for n in names}
with open(pref + "_таблица.csv", "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["вариант", "N", "габарит X, мм", "габарит Y, мм", "КНД 33 ГГц", "КНД 34 ГГц", "КНД 35 ГГц", "реализ. КУ 33/34/35, дБи",
                "УБЛ φ0/45/90 на 34 ГГц, дБ", "худшая УБЛ 33–35, дБ", "2θ0,5 на 34 ГГц, °", "КСВН макс. 33–35 (худш./медиана)", "КСВН макс. 32–35"])
    for n, o in M.items():
        ff = o["ff"]
        g = lambda f, k: ff[f][k] if f in ff else float("nan")
        worst = max(ff[f]["cuts"][c]["sll"] for f in ff if 33 <= float(f) <= 35 for c in (0, 45, 90) if ff[f]["cuts"][c]["sll"] is not None)
        a, b = vs_stats(o, 33, 35)
        c_, _ = vs_stats(o, 32, 35)
        w.writerow([n, o["N"], ru("%.1f" % o["footprint"][0]), ru("%.1f" % o["footprint"][1])] +
                   [ru("%.2f" % g(f, "Dco0")) for f in ("33", "34", "35")] +
                   ["/".join(ru("%.1f" % g(f, "RGco0")) for f in ("33", "34", "35")),
                    "/".join(ru("%.1f" % ff["34"]["cuts"][c]["sll"]) for c in (0, 45, 90)) if "34" in ff else "",
                    ru("%.1f" % worst), ru("%.0f" % ff["34"]["cuts"][0]["hpbw"]) if "34" in ff else "",
                    ru("%.2f/%.2f" % (a, b)) if a else "", ru("%.2f" % c_) if c_ else ""])
fig, ax = plt.subplots(figsize=(9.5, 6))
for n, o in M.items():
    A = o["footprint"][0] * o["footprint"][1] / 100
    D = np.mean([o["ff"][f]["Dco0"] for f in ("33", "34", "35") if f in o["ff"]])
    mk = "o" if n.startswith("p20") else "s"
    ax.plot(A, D, mk, ms=8)
    ax.annotate("%s\n(N=%d)" % (n, o["N"]), (A, D), textcoords="offset points", xytext=(6, -4), fontsize=7.5)
Aa = np.linspace(8, 36, 50)
lam = 299.792458 / 34
ax.plot(Aa, 10 * np.log10(4 * np.pi * Aa * 100 / lam ** 2), "k:", lw=1, label="предел 4πS/λ² (34 ГГц) по габариту")
ax.set_xlabel("Габарит раскрыва, см²")
ax.set_ylabel("КНД, дБи (среднее 33/34/35 ГГц, ко-пол.)")
ax.grid(alpha=0.3)
ax.xaxis.set_major_formatter(C)
ax.yaxis.set_major_formatter(C)
ax.legend(fontsize=8, frameon=False)
ax.set_title("Варианты решётки: габарит и направленность (CST TD, сетка 12 на λ, ABS tgδ 0,0055)", fontsize=10)
fig.tight_layout()
fig.savefig(pref + "_габарит_КНД.png", dpi=120)
plt.close(fig)
if show:
    fig, axs = plt.subplots(1, 3, figsize=(17, 5))
    cols = plt.cm.tab10(np.arange(10))
    for a_, c in zip(axs, (0, 45, 90)):
        for n, col in zip(show, cols):
            cut = M[n]["ff"]["34"]["cuts"][c]
            a_.plot(cut["x"], cut["co"], color=col, lw=1.5, label="%s: %s дБи" % (LBL.get(n, n), ru("%.1f" % max(cut["co"]))))
        a_.set_xlim(-90, 90)
        a_.set_ylim(-15, 26)
        a_.grid(alpha=0.3)
        a_.xaxis.set_major_formatter(C)
        a_.yaxis.set_major_formatter(C)
        a_.set_xlabel("θ, град (φ = %s°), 34 ГГц" % c)
        a_.set_ylabel("КНД (ко-пол.), дБи")
        a_.legend(fontsize=7.5, frameon=False, loc="upper right")
    fig.tight_layout()
    fig.savefig(pref + "_ДН_34ГГц.png", dpi=115)
    plt.close(fig)
    fig, a_ = plt.subplots(figsize=(11, 5))
    a_.axvspan(33, 35, color="#e8e8e8", lw=0, zorder=0)
    for n, col in zip(show, cols):
        for k, (p, d) in enumerate(sorted(M[n]["vswr"].items())):
            a_.plot(d["f"], d["v"], color=col, lw=1.0, label=LBL.get(n, n) if k == 0 else None)
    a_.axhline(1.25, color="#c0392b", ls="--", lw=1, label="КСВН 1,25")
    a_.set_xlim(32, 35)
    a_.set_ylim(1, 2.2)
    a_.grid(alpha=0.3)
    a_.xaxis.set_major_formatter(C)
    a_.yaxis.set_major_formatter(C)
    a_.set_xlabel("Частота, ГГц")
    a_.set_ylabel("Активный КСВН портов")
    a_.legend(fontsize=8, frameon=False)
    fig.tight_layout()
    fig.savefig(pref + "_КСВН.png", dpi=115)
    plt.close(fig)
print("ok")
