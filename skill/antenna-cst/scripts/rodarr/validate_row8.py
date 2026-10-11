"""Validation of the network-cascade method: radiator-only 1x8 (full-wave, per-port excitation) cascaded
with the twin-toroid phase shifter model vs. the full-wave 1x8 array WITH the 8 ferrite phase shifters
inside the CST model (array_final_bs / array_final_30)."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cascade import RadArray, PhaseShifter, RES

arr = RadArray("row8")
ps = PhaseShifter()
cases = {"final_bs": np.ones(8), "final_30": np.array(json.load(open(os.path.join(RES, "m_levels_30.json")))["m"])}
fig, ax = plt.subplots(1, 3, figsize=(17, 4.5))
ip0, ip180 = 0, int(round(180 / arr.dph))
th = arr.th[arr.th <= 90]
for k, (name, m) in enumerate(cases.items()):
    fw = json.load(open(os.path.join(RES, f"array_{name}.json")))
    aA, gin = arr.solve(ps, m)
    for fr, c in ((14.3, "C1"), (13.6, "C0"), (15.0, "C2")):
        kf = np.argmin(abs(arr.f - fr))
        G = arr.pattern(fr, aA[kf])
        x = np.concatenate([-th[::-1], th]); y = np.concatenate([G[:len(th), ip180][::-1], G[:len(th), ip0]])
        full = np.array(fw["ff"][f"farfield (f={fr}) [equal]"]["0"])
        sel = (full[:, 0] >= -90) & (full[:, 0] <= 90)
        if fr == 14.3:
            ax[k].plot(full[sel, 0], full[sel, 1], "k-", lw=2.2, label="полная модель (ферриты внутри)")
            ax[k].plot(x, y, "--", color=c, lw=1.6, label="каскад (излучатели + S-пар. ФВ)")
        i1, i2 = np.argmax(y), np.argmax(full[sel, 1])
        print(f"{name} {fr}: cascade peak {x[i1]:5.1f} deg {y[i1]:5.2f} dBi | full-wave peak {full[sel,0][i2]:5.1f} deg {full[sel,1][i2]:5.2f} dBi")
    ax[k].set_xlim(-90, 90); ax[k].set_ylim(-20, 20); ax[k].grid(True); ax[k].legend(fontsize=8)
    ax[k].set_title(f"1x8, {'нормаль' if name == 'final_bs' else '30°'}: 14.3 ГГц"); ax[k].set_xlabel("θ, град (φ=0)")
    vs_c = (1 + abs(gin)) / (1 - abs(gin))
    b = (arr.f >= 13.585) & (arr.f <= 15.015)
    vs_f = []
    for n in range(1, 9):
        r = fw["s"][f"1D Results\\S-Parameters\\S{n},equal"]
        g = np.abs([complex(*z) for z in r["y"]]); ff = np.array(r["f"]); bb = (ff >= 13.585) & (ff <= 15.015)
        vs_f.append(((1 + g) / (1 - g))[bb].max())
        if n in (1, 4):
            ax[2].plot(ff, (1 + g) / (1 - g), "-", color=f"C{n}", label=f"{name} кан.{n} полная")
            ax[2].plot(arr.f, vs_c[:, n - 1], "--", color=f"C{n}", label=f"{name} кан.{n} каскад")
    print(name, "max VSWR per channel  cascade:", np.round(vs_c[b].max(axis=0), 2), " full:", np.round(vs_f, 2))
ax[2].axvspan(13.585, 15.015, color="0.92", zorder=0); ax[2].set_ylim(1, 1.8); ax[2].grid(True)
ax[2].legend(fontsize=6); ax[2].set_title("активный КСВН: каскад vs полная модель"); ax[2].set_xlabel("f, ГГц")
plt.tight_layout()
plt.savefig(os.path.join(RES, "FIG_validation_row8.png"), dpi=110)
