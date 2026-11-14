# -*- coding: utf-8 -*-
"""Полная матрица «расстановка × (шаг, излучатель)» после дозаполнения 20.10.2026.
  python matrix_report.py  -> итог\\Матрица_расстановок.csv, итог\\matrix.json, итог\\Матрица_*.png
Метрики: КНД (макс. по полусфере) 33/34/35 ГГц, худший УБЛ 33–35 по всей полусфере (beam2d), активный КСВН макс. 33–35."""
import csv
import json
import os

import numpy as np

from metrics import W, beam2d, metrics, vs_stats

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "итог")
os.makedirs(OUT, exist_ok=True)
LAYOUTS = [("p20", "крест 20"), ("g21", "5×5 без углов (21)"), ("g25", "5×5 (25)"), ("g32", "6×6 без углов (32)"), ("g36", "6×6 (36)"),
           ("p20T", "крест 20, спад cos²")]
GROUPS = [("A", "шаг 8 мм, E1", "d8_E1"), ("C", "шаг 8 мм, S", "d8_S"), ("B", "шаг 6,5 мм, S", "d6p5_S"),
          ("C'", "шаг 8 мм, S, стержень 16 мм", "d8_SL16"), ("B'", "шаг 6,5 мм, S, стержень 16 мм", "d6p5_SL16")]
CASES = [("bs", ""), ("E20", "_E20"), ("H20", "_H20"), ("D20", "_D20")]
FR = ("33", "34", "35")


def have(n):
    return os.path.exists(os.path.join(W, n + "_out", "summary.json"))


rows, M = [], {}
for gk, gname, suf in GROUPS:
    for lk, lname in LAYOUTS:
        base = "%s_%s" % (lk, suf)
        if not have(base):
            continue
        o0 = metrics(base)
        rec = {"group": gk, "layout": lk, "base": base, "N": o0["N"], "foot": round(o0["footprint"][0], 1), "cases": {}}
        for ck, cs in CASES:
            n = base + cs
            if not have(n):
                continue
            o = metrics(n) if cs else o0
            bb = [beam2d(n, f) for f in FR]
            vw, vm = vs_stats(o, 33, 35)
            rec["cases"][ck] = {"D": [round(b["Dmax"], 2) for b in bb], "sll": [round(b["sll"], 1) for b in bb],
                                "sll_worst": round(max(b["sll"] for b in bb), 1), "th": [b["th"] for b in bb], "vswr": round(vw, 2),
                                "eff": [round(o["ff"][f]["eff_tot"], 3) for f in FR]}
        M[base] = rec
        c = rec["cases"]
        g = lambda k, key: (c[k][key] if k in c else None)
        line = [gk, gname, lname, rec["N"], str(rec["foot"]).replace(".", ","),
                ("%.1f–%.1f" % (min(c["bs"]["D"]), max(c["bs"]["D"]))).replace(".", ",") if "bs" in c else "",
                ("%.1f–%.1f" % (min(c["H20"]["D"]), max(c["H20"]["D"]))).replace(".", ",") if "H20" in c else ""]
        line += [("%.1f" % g(k, "sll_worst")).replace(".", ",") if k in c else "—" for k, _ in CASES]
        line += [("%.2f" % max(c[k]["vswr"] for k in c)).replace(".", ",")]
        rows.append(line)
        print(" | ".join(str(x) for x in line))
with open(os.path.join(OUT, "Матрица_расстановок.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["группа", "шаг/излучатель", "расстановка", "N", "габарит, мм", "КНД норм. 33–35, дБи", "КНД 20° H 33–35, дБи",
                "УБЛ норм., дБ", "УБЛ 20° E, дБ", "УБЛ 20° H, дБ", "УБЛ 20°+20°, дБ", "акт. КСВН макс. (все лучи)"])
    w.writerows(rows)
json.dump(M, open(os.path.join(OUT, "matrix.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- рисунки: худший УБЛ (4 направления) и КНД по нормали для каждой клетки матрицы
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9})
fig, axs = plt.subplots(1, 5, figsize=(17, 4.6), gridspec_kw={"width_ratios": [1, 1, 1, 1, 1]})
titles = ["КНД по нормали, дБи (сред. 33–35)", "УБЛ по нормали, дБ", "УБЛ 20° E, дБ", "УБЛ 20° H, дБ", "УБЛ 20°+20°, дБ"]
for ai, ax in enumerate(axs):
    A = np.full((len(LAYOUTS), len(GROUPS)), np.nan)
    for i, (lk, _) in enumerate(LAYOUTS):
        for j, (gk, _, suf) in enumerate(GROUPS):
            r = M.get("%s_%s" % (lk, suf))
            if not r:
                continue
            if ai == 0 and "bs" in r["cases"]:
                A[i, j] = np.mean(r["cases"]["bs"]["D"])
            elif ai > 0:
                ck = CASES[ai - 1][0]
                if ck in r["cases"]:
                    A[i, j] = r["cases"][ck]["sll_worst"]
    cmap = "viridis" if ai == 0 else "RdYlGn_r"
    vmin, vmax = (20.5, 25.5) if ai == 0 else (-20, -7)
    im = ax.imshow(A, cmap=cmap, vmin=vmin, vmax=vmax, aspect="auto")
    for i in range(A.shape[0]):
        for j in range(A.shape[1]):
            ax.text(j, i, "—" if np.isnan(A[i, j]) else ("%.1f" % A[i, j]).replace(".", ","), ha="center", va="center", fontsize=8,
                    color="k" if np.isnan(A[i, j]) or ai > 0 else "w")
    ax.set_xticks(range(len(GROUPS)))
    ax.set_xticklabels([g[0] + "\n" + g[1].replace(", ", "\n", 1) for g in GROUPS], fontsize=7)
    ax.set_yticks(range(len(LAYOUTS)))
    ax.set_yticklabels([l[1] for l in LAYOUTS] if ai == 0 else [])
    ax.set_title(titles[ai], fontsize=9)
fig.suptitle("Расстановки элементов ФАР Ka (33–35 ГГц): полная матрица, худшие значения в полосе", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "Матрица_расстановок.png"), dpi=130)
print("готово:", len(M), "вариантов")
