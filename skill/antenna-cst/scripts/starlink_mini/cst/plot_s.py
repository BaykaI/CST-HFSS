# -*- coding: utf-8 -*-
"""Кривые ячейки на нормали: |S11|, |S22|, |S21| и мост: |Г_R|, |Г_L|, развязка R-L; AR.
  plot_s.py out.png tag[:подпись] [tag2[:подпись] ...]"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import post

out = sys.argv[1]
items = [(a.split(":", 1) + [a])[:2] for a in sys.argv[2:]]
fig, axs = plt.subplots(1, 3, figsize=(17, 5), dpi=130)
db = lambda x: 20 * np.log10(np.abs(x) + 1e-12)
for ax in axs:
    ax.axvspan(10.7, 12.7, color="#dfe9f5", zorder=0)
    ax.axvspan(14.0, 14.5, color="#f8e3d0", zorder=0)
    ax.grid(True, color="0.85")
    ax.set_xlabel("f, ГГц")
    ax.set_xlim(10, 15.5)
ls = ["-", "--", ":", "-."]
for i, (tag, lab) in enumerate(items):
    o, m = post.analyze(tag)
    f = o["f"]
    axs[0].plot(f, db(o["s11"]), color="#1f4e8c", ls=ls[i % 4], label="|S11| (щель A) " + lab)
    axs[0].plot(f, db(o["s22"]), color="#c0392b", ls=ls[i % 4], label="|S22| (щель B) " + lab)
    axs[0].plot(f, db(o["s12"]), color="0.4", ls=ls[i % 4], label="|S21| " + lab)
    axs[1].plot(f, db(o["gR"]), color="#1f4e8c", ls=ls[i % 4], label="|Г_R| " + lab)
    axs[1].plot(f, db(o["gL"]), color="#e07b00", ls=ls[i % 4], label="|Г_L| " + lab)
    axs[1].plot(f, db(o["isoR"]), color="0.4", ls=ls[i % 4], label="утечка R -> L " + lab)
    if "AR_R" in o:
        axs[2].plot(f, o["AR_R"], color="#1f4e8c", ls=ls[i % 4], label="AR порт R " + lab)
        axs[2].plot(f, o["AR_L"], color="#e07b00", ls=ls[i % 4], label="AR порт L " + lab)
for ax in axs[:2]:
    ax.axhline(-9.54, color="#b03030", ls="--", lw=1)
    ax.set_ylim(-40, 0)
    ax.set_ylabel("дБ")
axs[0].set_title("Линейные порты (K_стU 2 = -9,5 дБ)")
axs[1].set_title("Через идеальный мост 90°")
axs[2].axhline(3, color="#b03030", ls="--", lw=1)
axs[2].set_ylim(0, 20)
axs[2].set_ylabel("AR, дБ")
axs[2].set_title("Коэффициент эллиптичности по нормали")
for ax in axs:
    ax.legend(fontsize=7, loc="lower right")
fig.suptitle("Ячейка Флоке Starlink Mini, нормаль; синим приём 10,7-12,7, оранжевым передача 14,0-14,5 ГГц")
fig.tight_layout()
fig.savefig(out)
print("ok")
