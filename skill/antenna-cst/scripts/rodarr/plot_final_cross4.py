"""Final figures for the 48-element cross (4-row arms, cos taper) with dual-mode rod phase shifters,
magnetization states after phase-wrap optimisation (wrap_opt_cross4_cos.json)."""
import json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cascade import RadArray, PhaseShifter, beam_stats_true, RES

arr = RadArray("cross4")
ps = PhaseShifter(files=("dual_final.json", "dual_final_B.json"))
rx, ry = abs(arr.xy[:, 0]).max() + 6, abs(arr.xy[:, 1]).max() + 5
W = (0.35 + 0.65 * np.cos(np.pi * arr.xy[:, 0] / (2 * rx)) ** 2) * (0.35 + 0.65 * np.cos(np.pi * arr.xy[:, 1] / (2 * ry)) ** 2)
PSRC = float((W ** 2).sum())
wo = json.load(open(os.path.join(RES, "wrap_opt_cross4_cos.json")))
summ = json.load(open(os.path.join(RES, "cross_cross4_cos_summary.json")))
states = {"0,0": np.ones(arr.N)}
states.update({k: np.array(v["m"]) for k, v in wo.items()})
band = (arr.f >= 13.585) & (arr.f <= 15.015)

fig = plt.figure(figsize=(17, 9.5))
# layout with amplitudes
a0 = fig.add_subplot(2, 3, 1)
sc = a0.scatter(arr.xy[:, 0], arr.xy[:, 1], c=20 * np.log10(W / W.max()), s=260, marker="s", cmap="viridis")
a0.set_aspect("equal"); a0.set_title("Крест 48 эл. (шаг 12×10 мм): амплитуды, дБ"); fig.colorbar(sc, ax=a0)
a0.set_xlabel("x, мм"); a0.set_ylabel("y, мм")
rows = []
for n, (key, phc) in enumerate([("30,0", 0), ("30,90", 90), ("30,45", 45)], start=2):
    ax = fig.add_subplot(2, 3, n)
    m = states[key]
    aA, gin = arr.solve(ps, m, W)
    ip, ipo = int(round(phc / arr.dph)), int(round((phc + 180) % 360 / arr.dph)); msk = arr.th <= 90
    x = np.concatenate([-arr.th[msk][::-1], arr.th[msk]])
    for fr in sorted(arr.E):
        G = arr.pattern(fr, aA[np.argmin(abs(arr.f - fr))], PSRC)
        ax.plot(x, np.concatenate([G[msk, ipo][::-1], G[msk, ip]]), label=f"{fr} ГГц")
        st = beam_stats_true(arr, G); rows.append((key, fr, st["G"], st["SLL"]))
    aA0, _ = arr.solve(ps, states["0,0"], W)
    G0 = arr.pattern(14.3, aA0[np.argmin(abs(arr.f - 14.3))], PSRC)
    ax.plot(x, np.concatenate([G0[msk, ipo][::-1], G0[msk, ip]]), "k:", lw=1, label="нормаль 14.3")
    ax.axvline(30, color="r", ls=":", lw=1); ax.set_xlim(-90, 90); ax.set_ylim(-15, 25); ax.grid(True)
    ax.set_title(f"луч 30°, плоскость φ={phc}°"); ax.set_xlabel("θ, град"); ax.set_ylabel("реализ. КУ, дБи")
    ax.legend(fontsize=8)
# VSWR: total (power-weighted) and median channel
ax = fig.add_subplot(2, 3, 5)
for key in ("0,0", "30,0", "30,90", "30,45"):
    aA, gin = arr.solve(ps, states[key], W)
    g = np.sqrt((abs(gin * W) ** 2).sum(axis=1) / (W ** 2).sum())
    ax.plot(arr.f, (1 + g) / (1 - g), label=f"{key}: суммарный")
ax.axhline(1.25, color="r", ls="--", lw=1); ax.axvspan(13.585, 15.015, color="0.92", zorder=0)
ax.set_ylim(1, 2.2); ax.grid(True); ax.set_xlabel("f, ГГц"); ax.set_title("Суммарный (по мощности) КСВН решётки")
ax.legend(fontsize=8)
ax = fig.add_subplot(2, 3, 6)
for key in ("0,0", "30,0", "30,90", "30,45"):
    aA, gin = arr.solve(ps, states[key], W)
    vs = (1 + abs(gin)) / (1 - abs(gin))
    ax.plot(arr.f, np.median(vs, axis=1), label=f"{key}: медиана каналов")
ax.axhline(1.25, color="r", ls="--", lw=1); ax.axvspan(13.585, 15.015, color="0.92", zorder=0)
ax.set_ylim(1, 2.2); ax.grid(True); ax.set_xlabel("f, ГГц"); ax.set_title("Активный КСВН: медиана по каналам")
ax.legend(fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(RES, "FIG6_cross48_final.png"), dpi=115)
for r in rows:
    print(f"{r[0]:6s} {r[1]:5.1f} GHz  G={r[2]:5.2f} dBi  SLL={r[3]:6.1f} dB")
for key in ("0,0", "30,0", "30,90", "30,45"):
    aA, gin = arr.solve(ps, states[key], W)
    g = np.sqrt((abs(gin * W) ** 2).sum(axis=1) / (W ** 2).sum())
    vs = (1 + abs(gin)) / (1 - abs(gin))
    print(key, "total VSWR max(band) %.2f  median-ch max(band) %.2f  worst ch %.2f" %
          (((1 + g) / (1 - g))[band].max(), np.median(vs[band].max(axis=0)), vs[band].max()))
