# -*- coding: utf-8 -*-
"""Сводный рисунок: канал с фазовращателем Фарадея и аттенюатором + магнитостатика защёлки."""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, r"C:\WORK\fps")
from channel import Channel

W = Path(r"C:\WORK\fps")
FR = np.array([13.5, 14.25, 15.0])
ch = Channel(np.linspace(13.3, 15.2, 39))
f = ch.f
mg = np.linspace(1, -1, 81)
S = np.array([ch.S(m, 0.0) for m in mg])                      # [m, f, 2, 2]
ref = S[0, :, 1, 0]
adv = -np.degrees(np.unwrap(np.angle(S[:, :, 1, 0] / ref), axis=0))
if adv[-1, 0] < 0:
    adv = -adv
ki = [int(np.argmin(abs(f - q))) for q in FR]

fig, ax = plt.subplots(2, 2, figsize=(12, 8.5))
a = ax[0, 0]
for k, q in zip(ki, FR):
    a.plot(mg, adv[:, k], label="%.2f ГГц" % q)
a.axhline(360, color="k", lw=0.8, ls="--")
a.set_xlabel("остаточный уровень m = M/Mr")
a.set_ylabel("фазовый сдвиг канала, °")
import os
a.set_title("Фазовращатель Фарадея: " + os.environ.get("CORE_FMT", "s=3.4 Lf=56").replace("_m%+.2f", "").replace("core_", ""), fontsize=9)
a.invert_xaxis()
a.grid(alpha=0.3)
a.legend()

a = ax[0, 1]
a.plot(mg, 20 * np.log10(np.abs(S[:, :, 0, 0])).max(1), label="|S11| макс. по полосе")
a.plot(mg, 20 * np.log10(np.abs(S[:, :, 1, 1])).max(1), label="|S22| макс. по полосе")
a.plot(mg, 20 * np.log10(np.abs(S[:, ki[1], 1, 0])) * 10, label="|S21|×10 на 14.25 (потери 0.43-0.6 дБ)")
a.set_xlabel("m")
a.set_ylabel("дБ")
a.set_title("Канал в сборе: переходы + аттенюатор + ФВ + ридж")
a.invert_xaxis()
a.grid(alpha=0.3)
a.legend()

a = ax[1, 0]
mag = np.linspace(0, 0.95, 40)
Sa = np.array([ch.S(1.0, x) for x in mag])
for k, q in zip(ki, FR):
    a.plot(mag, -20 * np.log10(np.abs(Sa[:, k, 1, 0]) / abs(Sa[0, k, 1, 0])), label="%.2f ГГц" % q)
a2 = a.twinx()
a2.plot(mag, np.degrees(np.angle(Sa[:, ki[1], 1, 0] / Sa[0, ki[1], 1, 0])), "k--", lw=1)
a2.set_ylabel("изменение фазы на 14.25, ° (штрих)")
a.set_xlabel("уровень ротатора аттенюатора m_a")
a.set_ylabel("ослабление, дБ")
a.set_title("Аттенюатор: ротатор Фарадея + поглощающие плёнки")
a.grid(alpha=0.3)
a.legend(loc="upper left")

a = ax[1, 1]
for tag, lab in (("ms12_ext4_lin", "скобы на 4 стороны, стержень продолжен"),
                 ("msLc8", "скобы на 2 стороны (2200 Гс, Lf=32)")):
    p = W / "out" / (tag + "_ms.json")
    if p.exists():
        d = json.load(open(p))
        a.plot(d["z"], np.abs(np.array(d["Hz_mean"]) / 79.577), "o-", label=lab)
a.axhline(1.0, color="r", ls="--", lw=1, label="Hc Li-феррита ~1-1.5 Э")
a.set_yscale("log")
a.set_xlabel("z вдоль участка Фарадея, мм")
a.set_ylabel("|H| размагничивания в стержне, Э")
a.set_title("Защёлка: поле в остаточном состоянии (скобы 2300НМС1)")
a.grid(alpha=0.3, which="both")
a.legend(fontsize=8)
fig.tight_layout()
fig.savefig(W / os.environ.get("PLOT_OUT", "faraday_ps.png"), dpi=130)
print("ok")
