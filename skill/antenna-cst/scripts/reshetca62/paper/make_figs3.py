# -*- coding: utf-8 -*-
"""Рисунки раздела «Практические ограничения»: сектор сканирования, ДН излучателей в составе решётки, ошибки возбуждения.
-> paper\\fig2\\fig10_scan.png, fig11_embedded.png, fig12_mc.png"""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

BASE = r"C:\WORK\reshetca62"
OUT = os.path.join(BASE, "paper", "fig2")
IT = os.path.join(BASE, "итог")
plt.rcParams.update({"font.family": "Times New Roman", "font.size": 8, "axes.linewidth": 0.6, "xtick.major.width": 0.6,
                     "ytick.major.width": 0.6, "lines.linewidth": 1.1, "legend.fontsize": 7, "legend.frameon": False,
                     "axes.labelsize": 8, "xtick.labelsize": 7.5, "ytick.labelsize": 7.5, "mathtext.fontset": "stix"})
ru = lambda s: s.replace(".", ",").replace("-", "−")
C = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)))
W1 = 3.38
FR = ("33", "34", "35")
SC = json.load(open(os.path.join(IT, "scan_sweep.json"), encoding="utf-8"))
EX = json.load(open(os.path.join(IT, "extra62.json"), encoding="utf-8"))
MC = json.load(open(os.path.join(IT, "mc_tol.json"), encoding="utf-8"))
FW = json.load(open(os.path.join(IT, "scan_fw.json"), encoding="utf-8")) if os.path.exists(os.path.join(IT, "scan_fw.json")) else {}


def fmt(a):
    a.xaxis.set_major_formatter(C)
    a.yaxis.set_major_formatter(C)
    a.grid(alpha=0.25, lw=0.4)


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=300)
    plt.close(fig)


# ---------- рис. 10: худший УБЛ (33–35 ГГц) в зависимости от угла отклонения, 5×5
CUR = [("C3", "#000000", "-", "8 мм, Т"), ("D3", "#1f4e8c", "-", "7 мм, Т"), ("B3", "#a33a1a", "-", "6,5 мм, Т"),
       ("C′3", "#000000", "--", "8 мм, ТУ"), ("D′3", "#1f4e8c", "--", "7 мм, ТУ"), ("B′3", "#a33a1a", "--", "6,5 мм, ТУ"),
       ("G3", "#5a5a5a", ":", "8 мм, Г")]
MK = {"C3": "o", "D3": "s", "B3": "^"}
fig, axs = plt.subplots(3, 1, figsize=(W1, 5.6), sharex=True)
for a, (pl, nm) in zip(axs, (("E", "а) E-плоскость"), ("H", "б) H-плоскость"), ("D", "в) диагональная плоскость"))):
    for k, col, ls, lab in CUR:
        if k not in SC:
            continue
        r = SC[k][pl]
        a.plot([x["th0"] for x in r], [x["worst"] for x in r], color=col, ls=ls, label=lab)
    for k, mk in MK.items():
        pts = [(th, v) for th, v in FW.get(k, {}).get(pl, {}).items()]
        if pts:
            a.plot([float(t) for t, _ in pts], [v for _, v in pts], mk, mfc="none", color=dict((c[0], c[1]) for c in CUR)[k], ms=4)
    a.axhline(-10, color="k", lw=0.5, ls=(0, (4, 3)))
    a.set_ylim(-20, 7)
    a.set_xlim(0, 40)
    a.set_title(nm, fontsize=7.5, loc="left")
    a.set_ylabel("Худший УБЛ, дБ")
    fmt(a)
axs[-1].set_xlabel("Угол отклонения луча θ₀, град")
h, l = axs[0].get_legend_handles_labels()
fig.legend(h, l, ncol=4, loc="upper center", fontsize=6.5, handlelength=2.2, columnspacing=0.8)
fig.tight_layout(h_pad=0.4, rect=(0, 0, 1, 0.94))
save(fig, "fig10_scan.png")

# ---------- рис. 11: ДН излучателей в составе решётки (34 ГГц): центральный, краевой, угловой
fig, axs = plt.subplots(2, 2, figsize=(W1, 4.0), sharex=True, sharey=True)
x = np.arange(-90, 91)
for row, (k, d, nm) in enumerate((("C3", 16.0, "8 мм"), ("B3", 13.0, "6,5 мм"))):
    e = EX["emb"][k]
    pos = np.array(e["pos"])
    sel = [("центральный", (0, 0), "#000000", "-"), ("краевой (на оси x)", (d, 0), "#1f4e8c", "--"),
           ("краевой (на оси y)", (0, d), "#a33a1a", "-."), ("угловой", (d, d), "#5a5a5a", ":")]
    for col_i, pl in enumerate(("E", "H")):
        a = axs[row, col_i]
        for lab, (px, py), col, ls in sel:
            n = int(np.argmin(np.hypot(pos[:, 0] - px, pos[:, 1] - py)))
            g = np.array(e["cuts"]["34"][n][pl])[-181:] + 10 * np.log10(max(e["eta"][n], 1e-6))
            a.plot(x, g, color=col, ls=ls, lw=0.9, label=lab)
        a.set_ylim(-15, 15)
        a.set_xlim(-90, 90)
        a.set_xticks([-90, -45, 0, 45, 90])
        a.set_title("%s) %s, %s-плоскость" % ("абвг"[row * 2 + col_i], nm, pl), fontsize=7.5, loc="left")
        fmt(a)
    axs[row, 0].set_ylabel("КУ, дБи")
for a in axs[-1]:
    a.set_xlabel("θ, град")
h, l = axs[0, 0].get_legend_handles_labels()
fig.legend(h, l, ncol=2, fontsize=6.5, loc="lower center", handlelength=2.2)
fig.tight_layout(h_pad=0.3, w_pad=0.3, rect=(0, 0.08, 1, 1))
save(fig, "fig11_embedded.png")

# ---------- рис. 12: ошибки возбуждения - худший УБЛ (среднее и 10–90 %) от уровня ошибок
LV = ["nom", "e1", "e2", "e3"]
XL = ["0", "0,25 дБ\n2,5°", "0,5 дБ\n5°", "1 дБ\n10°"]
LAWS = {"C3": [("p04", "p = 0,4"), ("p06", "p = 0,6"), ("uni", "равномерное"), ("best2", "подбор"), ("dc20", "Чебышёв 20 дБ"),
               ("ty25", "Тейлор 25 дБ")],
        "C1": [("p04", "p = 0,4"), ("p02", "p = 0,2"), ("arm", "1 / 0,5 / 0,36"), ("best2", "подбор"), ("dc35", "Чебышёв 35 дБ")]}
COL = ["#000000", "#1f4e8c", "#a33a1a", "#2e7d32", "#7b1fa2", "#5a5a5a"]
fig, axs = plt.subplots(2, 1, figsize=(W1, 4.4))
for a, (k, nm) in zip(axs, (("C3", "а) 5×5 (8 мм, Т)"), ("C1", "б) крест (8 мм, Т)"))):
    for i, (tg, lab) in enumerate(LAWS[k]):
        r = MC[k][tg]
        m = [r["nom"]["worst"]] + [r[lv]["worst"]["mean"] for lv in LV[1:]]
        lo = [r["nom"]["worst"]] + [r[lv]["worst"]["p10"] for lv in LV[1:]]
        hi = [r["nom"]["worst"]] + [r[lv]["worst"]["p90"] for lv in LV[1:]]
        xx = np.arange(4) + (i - len(LAWS[k]) / 2) * 0.05
        a.errorbar(xx, m, yerr=[np.array(m) - lo, np.array(hi) - m], color=COL[i], marker="os^dvx"[i], ms=3, lw=0.9,
                   capsize=1.5, elinewidth=0.6, label=lab)
    fmt(a)
    a.set_xticks(range(4))
    a.set_xticklabels(XL)
    a.set_title(nm, fontsize=7.5, loc="left")
    a.set_ylabel("Худший УБЛ, дБ")
    a.legend(ncol=2, fontsize=6.3, loc="upper left")
axs[0].set_ylim(-13, -7.5)
axs[1].set_ylim(-13, -7.5)
axs[-1].set_xlabel("СКО ошибок амплитуды и фазы в каналах")
fig.tight_layout(h_pad=0.4)
save(fig, "fig12_mc.png")
print("ok")
