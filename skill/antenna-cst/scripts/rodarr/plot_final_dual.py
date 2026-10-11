"""Final figure for the dual-mode (Faraday) latching rod phase shifter with magnetic yokes."""
import json, os
import numpy as np
from scipy.interpolate import PchipInterpolator
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cascade import PhaseShifter, RES

ps = PhaseShifter(files=("dual_final.json", "dual_final_B.json"))
f = ps.f; band = (f >= 13.585) & (f <= 15.015); i0 = ps.i0
fig, ax = plt.subplots(2, 2, figsize=(12, 8.5))
cols = plt.cm.viridis(np.linspace(0, 0.9, len(ps.m)))
for c, m, s11, s21 in zip(cols, ps.m, ps.s11, ps.s21):
    ax[0, 0].plot(f, 20 * np.log10(abs(s11)), color=c, label=f"m = {m:+.2f}")
    ax[0, 1].plot(f, -20 * np.log10(abs(s21)), color=c, label=f"m = {m:+.2f}")
    ax[1, 1].plot(f, np.degrees(ps.adv[list(ps.m).index(m)]), color=c, label=f"m = {m:+.2f}")
ax[0, 0].axhline(20 * np.log10(0.25 / 2.25), color="r", ls="--", lw=1, label="КСВН 1.25")
ax[0, 0].set_ylim(-45, -5); ax[0, 0].set_title("Двухмодовый ФВ на стержне: |S11|, дБ")
ax[0, 1].set_ylim(0, 1.2); ax[0, 1].set_title("Прямые потери, дБ")
mm = np.linspace(-1, 1, 201)
for fx, c in ((13.585, "C0"), (14.3, "C1"), (15.015, "C2")):
    j = np.argmin(abs(f - fx))
    ax[1, 0].plot(mm, PchipInterpolator(ps.m, ps.adv[:, j])(mm) * 180 / np.pi, c, label=f"{fx} ГГц")
    ax[1, 0].plot(ps.m, np.degrees(ps.adv[:, j]), c + "o", ms=4)
ax[1, 0].axhline(360, color="k", ls=":", lw=1)
ax[1, 0].set_xlabel("m = M / Mr (продольная остаточная намагниченность стержня)")
ax[1, 0].set_ylabel("фазовый сдвиг, град"); ax[1, 0].set_title("Управляющая характеристика")
ax[1, 1].set_title("Фазовый сдвиг относительно наиболее запаздывающего состояния, град")
for a in ax.flat:
    a.grid(True)
    if a is not ax[1, 0]:
        a.axvspan(13.585, 15.015, color="0.92", zorder=0); a.set_xlabel("f, ГГц")
    a.legend(fontsize=7)
plt.tight_layout(); plt.savefig(os.path.join(RES, "FIG5_dual_mode_ps.png"), dpi=120)
print("levels", ps.m)
print("S11 max in band over states: %.1f dB" % max(20 * np.log10(abs(s[band]).max()) for s in ps.s11))
print("IL in band: %.2f .. %.2f dB" % (min((-20 * np.log10(abs(s[band]))).min() for s in ps.s21),
                                       max((-20 * np.log10(abs(s[band]))).max() for s in ps.s21)))
for fx in (13.585, 14.3, 15.015):
    j = np.argmin(abs(f - fx)); print(f"range at {fx}: {np.degrees(ps.adv[:, j].max() - ps.adv[:, j].min()):.0f} deg")
