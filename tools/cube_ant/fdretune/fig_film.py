# -*- coding: utf-8 -*-
"""Резонанс под нижней платой: K_стU(f) и доля потерь в нижней плате при разной плёнке между нижней платой и гранью.
  python -B fig_film.py -> плёнка_под_нижней_платой.png"""
import json
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(r"C:\WORK\cube_ant")
FD = ROOT / "fdcheck"
OUT = ROOT / "fdretune"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.formatter.use_locale": False})
RUNS = [("F1_c2_fd_ff", "воздух 0,1 мм (модель номинала)", "k"),
        ("FR_ga05_fd", "воздух 0,05 мм", "tab:red"),
        ("FR_pi_fd", "полиимид 0,1 мм (ε 3,4) без воздуха", "tab:blue"),
        ("FR_pirp_fd", "полиимид 0,1 мм и доводка: штыри диска на радиусе 14,11", "tab:green")]


def comma(x, pos=None):
    return ("%g" % x).replace(".", ",")


def main():
    fig, axs = plt.subplots(1, 2, figsize=(13, 6.2))
    for name, lab, col in RUNS:
        if not (FD / name / "res.npz").exists():
            continue
        z = np.load(FD / name / "res.npz")
        f, K = z["f"], z["K"]
        s = (f >= 1.45) & (f <= 2.0)
        axs[0].plot(f[s], K[s], color=col, lw=1.6, label=lab)
        pb = FD / name / "power_balance.json"
        if pb.exists():
            rows = json.load(open(pb, encoding="utf-8"))
            fr = np.array([r["f"] for r in rows])
            fr4 = np.array([100 * r["share"].get("FR4", 0) for r in rows])
            al = np.array([100 * r["share"].get("Al", 0) for r in rows])
            t = (fr >= 1.45) & (fr <= 2.0)
            axs[1].plot(fr[t], fr4[t], color=col, marker="o", lw=1.4, label="нижняя плата, " + lab)
            axs[1].plot(fr[t], al[t], color=col, marker="s", ls=":", lw=1.0, ms=4, label="алюминий куба, " + lab)
    for ax in axs:
        ax.axvspan(1.71, 1.88, color="0.92", zorder=0)
        ax.grid(alpha=0.3)
        ax.set_xlabel("частота, ГГц")
        ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(comma))
        ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(comma))
    axs[0].axhline(1.5, color="k", lw=0.8, ls="-.")
    axs[0].set_ylim(1, 3)
    axs[0].set_ylabel("K_стU")
    axs[0].set_title("K_стU у полосы 1710-1880 МГц (закрашена)")
    axs[0].legend(fontsize=8, loc="upper center")
    axs[1].set_ylabel("доля принятой мощности, %")
    axs[1].set_title("Потери в нижней плате и в грани куба (точки решателя)")
    axs[1].legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2)
    fig.suptitle("Резонанс под нижней платой: медь земли 99 x 99 мм над гранью куба, частота задаётся плёнкой "
                 "между нижней платой и гранью", fontsize=10)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(OUT / "плёнка_под_нижней_платой.png", dpi=120)


if __name__ == "__main__":
    main()
