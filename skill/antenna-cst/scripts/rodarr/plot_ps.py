"""Plot phase shifter results: S11, insertion loss, differential phase vs frequency for each m-level."""
import json, sys, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array"
tag = sys.argv[1]
d = json.load(open(os.path.join(ROOT, "results", tag + ".json")))
levels = sorted(d, key=float, reverse=True)
ref = levels[0]
f = np.array(d[ref]["f"])
s21r = np.array([complex(*v) for v in d[ref]["s21"]])
fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
for m in levels:
    s21 = np.array([complex(*v) for v in d[m]["s21"]])
    s11 = np.array([complex(*v) for v in d[m]["s11"]])
    dphi = np.degrees(np.unwrap(np.angle(s21 / s21r)))
    dphi = -dphi  # phase delay relative to the reference state, deg
    ax[0].plot(f, 20 * np.log10(abs(s11)), label=f"m={float(m):+.2f}")
    ax[1].plot(f, -20 * np.log10(abs(s21)), label=f"m={float(m):+.2f}")
    ax[2].plot(f, np.mod(dphi + 1e-9, 360) if float(m) != float(ref) else dphi, label=f"m={float(m):+.2f}")
for a, t in zip(ax, ["|S11|, dB", "Insertion loss, dB", "Differential phase delay vs m=+1, deg"]):
    a.set_title(t); a.grid(True); a.set_xlabel("f, GHz")
    a.axvspan(13.585, 15.015, color="0.9", zorder=0)
ax[0].axhline(20 * np.log10(0.25 / 2.25), color="r", ls="--", lw=1)
ax[0].legend(fontsize=7)
plt.tight_layout()
out = os.path.join(ROOT, "results", tag + ".png")
plt.savefig(out, dpi=110)
b = (f >= 13.585) & (f <= 15.015)
i0 = np.argmin(abs(f - 14.3))
for m in levels:
    s21 = np.array([complex(*v) for v in d[m]["s21"]])
    s11 = np.array([complex(*v) for v in d[m]["s11"]])
    dphi = -np.degrees(np.unwrap(np.angle(s21 / s21r)))
    print(f"m={float(m):+.2f}  S11max={20*np.log10(abs(s11[b]).max()):6.1f} dB  IL(14.3)={-20*np.log10(abs(s21[i0])):.2f} dB"
          f"  dphi(13.585/14.3/15.015)= {dphi[b][0]:7.1f} {dphi[i0]:7.1f} {dphi[b][-1]:7.1f}")
print(out)
