"""Final figure for the latching ferrite phase shifter (Russian labels)."""
import json, os
import numpy as np
from scipy.interpolate import PchipInterpolator
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array"
d = json.load(open(os.path.join(ROOT, "results", "ps_final.json")))
ms = sorted((float(k) for k in d), reverse=True)
key = {float(k): k for k in d}
f = np.array(d[key[1.0]]["f"])
band = (f >= 13.585) & (f <= 15.015)
S21 = {m: np.array([complex(*v) for v in d[key[m]]["s21"]]) for m in ms}
S11 = {m: np.array([complex(*v) for v in d[key[m]]["s11"]]) for m in ms}
adv = np.degrees(np.unwrap(np.radians([np.degrees(np.angle(S21[m] / S21[1.0])) for m in ms]), axis=0))
lev = json.load(open(os.path.join(ROOT, "results", "m_levels_30.json")))

plt.rcParams.update({"font.size": 10})
fig, ax = plt.subplots(2, 2, figsize=(12, 8.5))
cols = plt.cm.viridis(np.linspace(0, 0.9, len(ms)))
for c, m in zip(cols, ms):
    ax[0, 0].plot(f, 20 * np.log10(abs(S11[m])), color=c, label=f"m = {m:+.1f}")
    ax[0, 1].plot(f, -20 * np.log10(abs(S21[m])), color=c, label=f"m = {m:+.1f}")
ax[0, 0].axhline(20 * np.log10(0.25 / 2.25), color="r", ls="--", lw=1, label="КСВН 1.25")
ax[0, 0].set_ylim(-60, -10); ax[0, 0].set_title("Фазовращатель: |S11|, дБ")
ax[0, 1].set_ylim(0, 0.6); ax[0, 1].set_title("Прямые потери, дБ")
mm = np.linspace(-1, 1, 201)
for fx, c in ((13.585, "C0"), (14.3, "C1"), (15.015, "C2")):
    j = np.argmin(abs(f - fx))
    ax[1, 0].plot(mm, PchipInterpolator(np.array(ms)[::-1], adv[::-1, j])(mm), c, label=f"{fx} ГГц")
    ax[1, 0].plot(ms, adv[:, j], c + "o", ms=4)
j0 = np.argmin(abs(f - 14.3))
for n, m in enumerate(lev["m"]):
    a = PchipInterpolator(np.array(ms)[::-1], adv[::-1, j0])(m)
    ax[1, 0].plot([m], [a], "k^", ms=6)
    ax[1, 0].annotate(f"{n+1}", (m, a), textcoords="offset points", xytext=(4, 4), fontsize=8)
ax[1, 0].set_xlabel("m = M / Mr (уровень остаточной намагниченности)")
ax[1, 0].set_ylabel("фазовый сдвиг относительно m=+1, град")
ax[1, 0].set_title("Управляющая характеристика (▲ — состояния элементов 1…8 для 30°)")
for c, m in zip(cols, ms):
    if m == 1.0:
        continue
    ax[1, 1].plot(f, adv[ms.index(m)], color=c, label=f"m = {m:+.1f}")
ax[1, 1].set_title("Дифференциальный фазовый сдвиг, град")
for a in ax.flat:
    a.grid(True)
    if a is not ax[1, 0]:
        a.axvspan(13.585, 15.015, color="0.92", zorder=0); a.set_xlabel("f, ГГц")
    a.legend(fontsize=7)
plt.tight_layout()
out = os.path.join(ROOT, "results", "FIG1_phase_shifter.png")
plt.savefig(out, dpi=120)
print(out)
print("S11 max in band over all states: %.1f dB" % max(20 * np.log10(abs(S11[m][band]).max()) for m in ms))
print("IL range in band: %.2f..%.2f dB" % (min(-20 * np.log10(abs(S21[m][band])).min() for m in ms),
                                          max(-20 * np.log10(abs(S21[m][band])).max() for m in ms)))
print("max diff phase at 13.585/14.3/15.015:", adv[-1][band][0].round(1), adv[-1][j0].round(1), adv[-1][band][-1].round(1))
