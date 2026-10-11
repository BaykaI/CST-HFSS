# -*- coding: utf-8 -*-
"""Рисунок СШП-анализа: профиль дальности (2 стороны), АЧХ/ФЧХ, моноимпульсная крутизна по частоте."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

W = r"C:\WORK\viv\work"
beams = [(0, 0), (30, 0), (30, 90), (30, 45)]
fig, ax = plt.subplots(1, 3, figsize=(16, 4.8))
for th0, ph0 in beams:
    d = np.load(W + r"\uwb_%d_%d.npz" % (th0, ph0))
    if (th0, ph0) == (30, 0):
        ax[0].plot(d["r"], d["p"], lw=1.2, label="луч (30°, 0°) без калибровки")
        ax[0].plot(d["r"], d["pc"], lw=1.2, label="луч (30°, 0°) с калибровкой тракта")
    H2 = d["H2"]
    f = d["f"]
    ax[1].plot(f, 20 * np.log10(np.abs(H2) / np.abs(H2).max()), label="(%d°, %d°)" % (th0, ph0))
    ph = np.unwrap(np.angle(H2))
    ax[2].plot(f, d["slope"][:, 0] / np.mean(d["slope"][:, 0]), label="(%d°, %d°)" % (th0, ph0))
ax[0].plot(d["ideal_r"], d["ideal_p"], "k--", lw=1, label="идеал (плоский отклик)")
ax[0].set_xlim(-60, 60)
ax[0].set_ylim(-60, 2)
ax[0].set_xlabel("дальность относительно цели, см")
ax[0].set_ylabel("дБ")
ax[0].set_title("Профиль дальности, 13.5-15 ГГц, окно Тейлора 30 дБ\nбез калибровки 11.5 см / плечи -19 дБ; с калибровкой 11.1 см / -30 дБ")
ax[0].grid(alpha=0.3)
ax[0].legend(fontsize=8)
ax[1].set_xlabel("f, ГГц")
ax[1].set_ylabel("|H|² норм., дБ")
ax[1].set_title("АЧХ решётки на цель (приём+передача)")
ax[1].grid(alpha=0.3)
ax[1].legend(fontsize=8)
f2 = np.linspace(13.5, 15, 10)
ax[2].plot(f2, f2 / 14.25, "k--", lw=1, label="∝ f (сужение луча)")
ax[2].set_xlabel("f, ГГц")
ax[2].set_ylabel("крутизна Δ/Σ отн. средней")
ax[2].set_title("Моноимпульс: крутизна по частоте\nсмещение нуля ≤ 0.27°")
ax[2].grid(alpha=0.3)
ax[2].legend(fontsize=8)
fig.tight_layout()
fig.savefig(W + r"\..\uwb.png", dpi=130)
print("ok")
