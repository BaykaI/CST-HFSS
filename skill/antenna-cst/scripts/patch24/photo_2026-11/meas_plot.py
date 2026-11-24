# -*- coding: utf-8 -*-
"""График «измерение и расчёт» для воздушного патча 2,45 ГГц правой круговой поляризации.
meas_plot.py <curve.csv> <out.png>
Измерение: кривая K_стU, оцифрованная с фотографии экрана анализатора цепей (столбцы f_GHz, K).
Расчёт: C:\\WORK\\patch24\\thick_fr4\\runs\\airF_x9\\data.npz (CST, мелкая сетка, с разъёмом SMA и кабелем 150 мм)."""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.ticker import FuncFormatter, MultipleLocator

csv, out = sys.argv[1], sys.argv[2]
d = np.genfromtxt(csv, delimiter=",", names=True)
fm, km = d["f_GHz"], d["K"]
c = np.load(r"C:\WORK\patch24\thick_fr4\runs\airF_x9\data.npz")
fc = c["f"]
g = np.abs(c["s11"])
kc = (1 + g) / (1 - g)

INK, INK2, GRID = "#0b0b0b", "#52514e", "#dddcd6"
C_MEAS, C_CALC = "#eb6834", "#2a78d6"          # проверенная пара (validate_palette: все проверки пройдены)
SURF = "#fcfcfb"
ru = lambda v, n=2: ("%.*f" % (n, v)).replace(".", ",")

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.edgecolor": INK2, "axes.labelcolor": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK})
fig, ax = plt.subplots(figsize=(10.5, 6.2), dpi=200)
fig.patch.set_facecolor(SURF)
ax.set_facecolor(SURF)
F0, F1 = 2.30, 2.68
ax.axvspan(2.40, 2.50, color="#e9e8e2", zorder=0)
ax.text(2.45, 1.965, "рабочая полоса 2,40-2,50 ГГц", ha="center", va="top", fontsize=9.5, color=INK2)
ax.axhline(1.4, color="#b3261e", lw=1.0, ls=(0, (6, 4)), zorder=1)
ax.text(F0 + 0.004, 1.388, "требование 1,4", ha="left", va="top", fontsize=9.5, color=INK2)

sc = (fc >= F0) & (fc <= F1)
ax.plot(fc[sc], kc[sc], color=C_CALC, lw=2.0, ls=(0, (7, 3)), label="расчёт (CST)", zorder=3)
ax.plot(fm, km, color=C_MEAS, lw=2.2, label="измерение, изготовленный образец", zorder=4)

# маркер анализатора: контрольная точка оцифровки
ax.plot([2.353424], [1.578], marker="o", ms=5, mfc=SURF, mec=INK, mew=1.2, zorder=6)
ax.annotate("маркер анализатора\n2,3534 ГГц: 1,578", xy=(2.353424, 1.578), xytext=(2.303, 1.455), fontsize=9, color=INK2,
            ha="left", va="center", arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))

# подписи характерных точек измерения
inb = (fm >= 2.40) & (fm <= 2.50)
i_max = int(np.argmax(np.where(inb, km, 0)))
ax.plot(fm[i_max], km[i_max], marker="o", ms=4, color=C_MEAS, zorder=6)
ax.annotate("в полосе не более %s" % ru(km[i_max]), xy=(fm[i_max], km[i_max]), xytext=(fm[i_max], km[i_max] + 0.13),
            fontsize=9.5, ha="center", va="bottom", color=INK, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.8))
i_min = int(np.argmin(km))
ax.annotate("минимум %s на %s ГГц" % (ru(km[i_min]), ru(fm[i_min], 3)), xy=(fm[i_min], km[i_min]),
            xytext=(fm[i_min] + 0.014, 1.012), fontsize=9, ha="left", va="bottom", color=INK2)
ax.plot(fm[i_min], km[i_min], marker="o", ms=4, color=C_MEAS, zorder=6)

ax.set_xlim(F0, F1)
ax.set_ylim(1.0, 2.0)
ax.xaxis.set_major_locator(MultipleLocator(0.05))
ax.yaxis.set_major_locator(MultipleLocator(0.1))
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: ru(v)))
ax.yaxis.set_major_formatter(FuncFormatter(lambda v, p: ru(v, 1)))
ax.grid(True, color=GRID, lw=0.7)
ax.set_axisbelow(True)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.set_xlabel("Частота, ГГц")
ax.set_ylabel("K$_{стU}$")
ax.legend(loc="upper center", bbox_to_anchor=(0.62, 0.88), frameon=True, facecolor=SURF, edgecolor=GRID, fontsize=10)
# прямые подписи кривых (цвет несёт линия, текст обычным цветом)
ax.text(2.3035, 1.955, "расчёт", ha="left", va="center", fontsize=9.5, color=INK2)
ax.text(2.6535, 1.93, "измерение", ha="right", va="center", fontsize=9.5, color=INK2)
fig.suptitle("Патч-антенна 2,45 ГГц правой круговой поляризации (две платы FR4 на стойках): измерение и расчёт",
             fontsize=12.5, x=0.5, y=0.975)
fig.text(0.012, 0.012, "Измеренная кривая оцифрована с фотографии экрана анализатора цепей, точность около 0,01 по K$_{стU}$.\n"
         "Расчёт: CST, мелкая сетка, с разъёмом SMA и кабелем 150 мм.", fontsize=8.5, color=INK2, ha="left", va="bottom")
fig.tight_layout(rect=(0, 0.06, 1, 0.955))
fig.savefig(out, facecolor=SURF)
print("сохранено", out)
