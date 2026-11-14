# -*- coding: utf-8 -*-
"""v15: широкий луч центральной семёрки сетки 37 с укороченным излучателем, своя таблица фаз на направление
(итог/perang4_pp_hex37_d7p2_U_c7_24.json). Сечения ДН в плоскости отклонения на 34 ГГц при θ0 = 10, 15, 20°:
полноволновой расчёт (work/fw17_10_*, fw17_15_*, fw18a_E20, fw16_H20, fw16_D20 — у последнего семёрка + 1 элемент),
сумма ДН с той же таблицей и сумма ДН с линейным набегом фазы -> paper/fig/fig_v15_wide.png, paper/fig_v15_wide.json"""
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
import numpy as np

BASE = r"C:\WORK\reshetca7"
sys.path.insert(0, BASE)
os.chdir(BASE)
from synth import Array, steer, TH, PH  # noqa: E402
from wide_lib import pattern as mpat, cut, X  # noqa: E402
from scan_study import wide_metrics, PLANES  # noqa: E402



def cst(name, f):
    S = json.load(open(os.path.join(BASE, "work", "%s_out" % name, "summary.json"), encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)


def cone_log():
    r = {}
    for fn in ("fw16_run.txt", "fw17_run.txt", "fw18_run.txt"):
        for ln in open(os.path.join(BASE, "logs", fn), encoding="utf-8", errors="replace"):
            m = re.match(r"(\S+) .*R35: (-?[\d.]+)", ln)
            if m:
                r[m.group(1)] = float(m.group(2))
    return r


CHK = {}
for fn in ("fw16_check.json", "fw17_10_check.json", "fw17_15_check.json", "fw18a_check.json", "fw18b_check.json"):
    CHK.update(json.load(open(os.path.join(BASE, "итог", fn), encoding="utf-8")))
R35 = cone_log()
RUN = {"E10": "fw17_10_E10", "H10": "fw17_10_H10", "D10": "fw17_10_D10", "E15": "fw17_15_E15", "H15": "fw17_15_H15",
       "D15": "fw17_15_D15", "E20": "fw18a_E20", "H20": "fw16_H20", "D20": "fw16_D20", "E5": "fw18b_E5", "H5": "fw18b_H5",
       "D5": "fw18b_D5"}
PA = json.load(open(os.path.join(BASE, "итог", "perang4_pp_hex37_d7p2_U_c7_24.json"), encoding="utf-8"))["res"]
A = Array("pp_hex37_d7p2_U")
r = np.hypot(*A.pos.T)
on7 = np.where(r < 7.5)[0]
ref = on7[np.argmin(r[on7])]
oth = [i for i in on7 if i != ref]


def a7(ph=None):
    a = np.zeros(A.N, complex)
    a[on7] = 1
    if ph is not None:
        a[oth] = np.exp(1j * np.radians(ph))
    return a


out = {}
for k, nm in RUN.items():
    c = CHK[nm]
    out[k] = {"run": nm, "set": c["plan"]["method"], "W": c["W"], "strict": c["strict"], "inplane": c["inplane"],
              "cone": R35.get(nm), "worst": max(c["strict"], c["inplane"], R35.get(nm, -99)), "model": c["plan"]["model_worst"],
              "vswr": c["vswr"], "point": c["point"]}
json.dump(out, open(os.path.join(BASE, "paper", "fig_v15_wide.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for k, v in out.items():
    print(k, v)

ru = lambda v, n=1: ("%.*f" % (n, v)).replace(".", ",").replace("-", "−")
comma = FuncFormatter(lambda v, _: ("%g" % v).replace(".", ",").replace("-", "−"))
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8})
fig, axs = plt.subplots(3, 3, figsize=(6.3, 6.6), sharey=True, sharex=True)
PLN = [("E", "E-плоскость"), ("H", "H-плоскость"), ("D", "диагональ")]
for rr, t0 in enumerate((10, 15, 20)):
    for ax, (pl, pn) in zip(axs[rr], PLN):
        key = "%s%d" % (pl, t0)
        ph0, ip = PLANES[pl]
        Dc = cst(RUN[key], "34")
        ax.plot(X[90:271], cut(Dc, ip)[90:271] - Dc[TH <= 90].max(), color="k", lw=1.7, ls="-")
        if key == "D20":                               # в CST проверен набор «семёрка + элемент 13»
            P13 = json.load(open(os.path.join(BASE, "итог", "perang4_pp_hex37_d7p2_U_c7+13_24.json"), encoding="utf-8"))["res"]
            on8 = np.array(sorted(set(on7) | {13}))
            a8 = np.zeros(A.N, complex)
            a8[on8] = 1
            a8[[i for i in on8 if i != ref]] = np.exp(1j * np.radians(P13[key]["ph"]))
            Dm = mpat(A, steer(A.pos, a8, float(t0), ph0), "34")
        else:
            Dm = mpat(A, steer(A.pos, a7(PA[key]["ph"]), float(t0), ph0), "34")
        ax.plot(X[90:271], cut(Dm, ip)[90:271] - Dm[TH <= 90].max(), color="k", lw=0.8, ls="--")
        Dl = mpat(A, steer(A.pos, a7(None), float(t0), ph0), "34")
        ax.plot(X[90:271], cut(Dl, ip)[90:271] - Dl[TH <= 90].max(), color="0.45", lw=0.7, ls=":")
        ax.axhline(-3, color="0.6", lw=0.5)
        ax.axhline(-10, color="0.45", lw=0.6, ls="-.")
        ax.plot([t0], [0.3], marker="v", color="k", ms=4, clip_on=False)
        ax.set_xlim(-90, 90)
        ax.set_ylim(-30, 0.5)
        ax.set_xticks([-90, -45, 0, 45, 90])
        ax.grid(lw=0.3, color="0.88")
        ax.xaxis.set_major_formatter(comma)
        ax.yaxis.set_major_formatter(comma)
        o = out[key]
        ax.text(-86, -29, "%s°; %s дБ%s" % (ru(o["W"], 0), ru(o["worst"]), "*" if "c7+" in o["set"] else ""), fontsize=6.6,
                bbox=dict(fc="w", ec="none", pad=0.5))
        ax.set_title("%s, θ₀ = %d°" % (pn, t0), fontsize=8, pad=2)
        if rr == 2:
            ax.set_xlabel("угол θ, град")
    axs[rr, 0].set_ylabel("уровень, дБ")
from matplotlib.lines import Line2D  # noqa: E402
h = [Line2D([], [], color="k", lw=1.7, label="полноволновой расчёт, своя таблица фаз"),
     Line2D([], [], color="k", lw=0.8, ls="--", label="сумма ДН (2), своя таблица фаз"),
     Line2D([], [], color="0.45", lw=0.7, ls=":", label="сумма ДН (2), линейный набег фазы")]
fig.legend(handles=h, loc="lower center", ncol=2, fontsize=6.8, frameon=False, bbox_to_anchor=(0.5, -0.005))
fig.tight_layout(rect=(0, 0.05, 1, 1), h_pad=0.6, w_pad=0.4)
fig.savefig(os.path.join(BASE, "paper", "fig", "fig_v15_wide.png"), dpi=300)
