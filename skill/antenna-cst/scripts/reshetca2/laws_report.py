# -*- coding: utf-8 -*-
"""Сводка исследования законов амплитудного распределения: итог\\Законы_спада.png, итог\\Законы_спада.csv"""
import csv
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "итог")
ARR = [("C3", "C3: 5×5, 8 мм, S"), ("C5", "C5: 6×6, 8 мм, S"), ("C1", "C1: крест, 8 мм, S"), ("B3", "B3: 5×5, 6,5 мм, S"),
       ("B4", "B4: 6×6 без углов, 6,5 мм, S"), ("A3", "A3: 5×5, 8 мм, E1"), ("A1", "A1: крест, 8 мм, E1")]
FAM = [("равномерный", "равномерный", "k", "*"), ("cos^", "cos^n на пьедестале", "#1f4e8c", "o"), ("Гаусс", "Гаусс", "#2a9d8f", "s"),
       ("Дольф", "Дольф–Чебышёв", "#a33a1a", "^"), ("Тейлор", "Тейлор", "#e76f51", "v"), ("биномиальный", "биномиальный", "#777", "x"),
       ("cos² пьедестал", "cos² раздельный", "#6a4c93", "D"), ("подъём", "подъём к краю", "#999", "+")]
ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, axs = plt.subplots(2, 4, figsize=(15, 7.4))
rows = []
for ax, (lab, title) in zip(axs.flat, ARR):
    L = json.load(open(os.path.join(OUT, "laws_%s.json" % lab), encoding="utf-8"))
    P = json.load(open(os.path.join(OUT, "pareto_%s.json" % lab), encoding="utf-8")) if os.path.exists(os.path.join(OUT, "pareto_%s.json" % lab)) else None
    laws = [r for r in L["laws"] if r["vswr"] < 2.0]
    for key, name, col, m in FAM:
        pts = [(r["Dbs"], r["worst"]) for r in laws if r["name"].startswith(key)]
        if pts:
            ax.plot(*zip(*pts), m, color=col, ms=5 if m != "*" else 10, mfc="none" if m in "osD^v" else col, label=name, lw=0)
    # текущий закон (как в статье) - синтез с амплитудами прямого варианта
    cur = L["verify"]
    Dcur = L["D_ref"]
    wcur = max(max(s for _, s in cur[c]["synth"]) for c in cur)
    ax.plot(Dcur, wcur, "o", ms=11, mfc="none", mec="#d62828", mew=2, label="закон в статье")
    allpts = [(r["Dbs"], r["worst"], r["name"]) for r in laws] + ([(f["Dbs"], f["worst"], "оптимум ДЭ") for f in P["front"]] if P else [])
    if P:
        fr = sorted((f["Dbs"], f["worst"]) for f in P["front"])
        ax.plot(*zip(*fr), "-", color="#d62828", lw=1.4, alpha=0.8, label="граница Парето (оптимум)")
    # недоминируемая огибающая всех найденных законов
    env = []
    for D, w, n in sorted(allpts, key=lambda t: -t[0]):
        if not env or w < env[-1][1] - 1e-9:
            env.append((D, w, n))
    ax.set_title(title, fontsize=9)
    ax.set_xlabel("КНД по нормали, дБи (среднее 33–35 ГГц)")
    ax.set_ylabel("худший УБЛ (4 луча, 33–35 ГГц), дБ")
    ax.grid(alpha=0.3)
    ax.invert_yaxis()
    # рекомендации: (1) наибольший КНД при УБЛ не хуже текущего; (2) наименьший УБЛ при КНД не ниже текущего
    better_D = max([p for p in allpts if p[1] <= wcur + 0.05], key=lambda p: p[0])
    better_S = min([p for p in allpts if p[0] >= Dcur - 0.05], key=lambda p: p[1])
    uni = next(r for r in laws if r["name"] == "равномерный")
    rows.append([lab, title.split(": ")[1], ru(Dcur, 2), ru(wcur), ru(uni["Dbs"], 2), ru(uni["worst"]),
                 better_D[2], ru(better_D[0], 2), ru(better_D[1]), better_S[2], ru(better_S[0], 2), ru(better_S[1]),
                 ru(min(p[1] for p in allpts))])
axs.flat[-1].axis("off")
h, l_ = axs.flat[0].get_legend_handles_labels()
axs.flat[-1].legend(h, l_, loc="center", fontsize=9, frameon=False)
fig.suptitle("Законы амплитудного распределения: КНД по нормали и худший УБЛ по нормали и трём направлениям 20° (синтез по ДН элементов в решётке)", fontsize=11)
fig.tight_layout()
fig.savefig(os.path.join(OUT, "Законы_спада.png"), dpi=130)
with open(os.path.join(OUT, "Законы_спада.csv"), "w", newline="", encoding="utf-8-sig") as fh:
    w = csv.writer(fh, delimiter=";")
    w.writerow(["решётка", "описание", "КНД, закон статьи", "худший УБЛ, закон статьи", "КНД, равномерный", "худший УБЛ, равномерный",
                "макс. КНД при УБЛ не хуже: закон", "КНД", "худший УБЛ", "мин. УБЛ при КНД не ниже: закон", "КНД", "худший УБЛ",
                "предел худшего УБЛ (лучшее найденное)"])
    w.writerows(rows)
for r in rows:
    print(" | ".join(r))
