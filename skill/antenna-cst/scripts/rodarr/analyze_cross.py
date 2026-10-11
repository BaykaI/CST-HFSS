"""2-D scanning analysis of a (cross-shaped) array: full-wave radiator data + ferrite phase shifters.
usage: python analyze_cross.py <shape> [suffix]"""
import sys, json, os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.tri import Triangulation
from cascade import RadArray, PhaseShifter, Channel, beam_stats_true as beam_stats, RES, F0

shape = sys.argv[1]
suffix = sys.argv[2] if len(sys.argv) > 2 else ""
arr = RadArray(shape, suffix)
PSKIND = os.environ.get("PS", "dual")
ps = (PhaseShifter(files=("dual_final.json", "dual_final_B.json")) if PSKIND == "dual" else PhaseShifter())
suffix = suffix + ("" if PSKIND == "dual" else "_toroid")
ISO = os.environ.get("ISO", "none")          # none | in (source side) | out (radiator side) | both
if ISO != "none":
    ps = Channel(ps, iso_in={} if ISO in ("in", "both") else None, iso_out={} if ISO in ("out", "both") else None)
    suffix = suffix + "_iso" + ISO
TAPER = os.environ.get("TAPER", "uniform")
if TAPER == "cos":          # fixed unequal feed divider: raised cosine on 0.35 pedestal along x and y
    rx, ry = abs(arr.xy[:, 0]).max() + 6, abs(arr.xy[:, 1]).max() + 5
    W = (0.35 + 0.65 * np.cos(np.pi * arr.xy[:, 0] / (2 * rx)) ** 2) * (0.35 + 0.65 * np.cos(np.pi * arr.xy[:, 1] / (2 * ry)) ** 2)
else:
    W = np.ones(arr.N)
PSRC = float((W ** 2).sum())
suffix = suffix + ("" if TAPER == "uniform" else "_" + TAPER)
print("taper:", TAPER, "amplitudes %.2f..%.2f" % (W.min(), W.max()))
print("phase shifter:", PSKIND, "levels", ps.m, "range at 14.3 GHz %.0f deg" % ps.range_deg())
band = (arr.f >= 13.585) & (arr.f <= 15.015)
SCANS = ([(0, 0), (30, 0), (30, 90), (30, 45), (45, 0), (45, 90), (45, 45), (45, 30), (45, 60)]
         if os.environ.get("WIDE") else [(0, 0), (30, 0), (30, 90), (30, 45), (20, 0), (20, 90), (20, 45), (10, 45), (30, 135)])
MAIN = [(0, 0), (45, 0), (45, 90), (45, 45)] if os.environ.get("WIDE") else [(0, 0), (30, 0), (30, 90), (30, 45)]
out = {"shape": shape, "N": arr.N, "scans": {}}
cache = {}
def peak_theta(G, ph0):
    ip = int(round(ph0 / arr.dph)) % len(arr.ph); g = G[:, ip]; i = int(np.argmax(g[: len(arr.th) // 2]))
    if 0 < i < len(g) - 1:
        return arr.th[i] + 0.5 * (g[i - 1] - g[i + 1]) / (g[i - 1] - 2 * g[i] + g[i + 1]) * arr.dth
    return arr.th[i]


def steer_corrected(th0, ph0):
    """Beam-pointing correction: commanded angle adjusted (secant) so that the peak at F0 is at th0."""
    k0 = np.argmin(abs(arr.f - F0))
    cmd, hist = th0, []
    for _ in range(4):
        m = arr.steer(ps, cmd, ph0, w=W)
        aA, _ = arr.solve(ps, m, W)
        err = th0 - peak_theta(arr.pattern(F0, aA[k0], PSRC), ph0)
        hist.append((cmd, err))
        if abs(err) < 0.15:
            break
        if len(hist) > 1 and hist[-1][1] != hist[-2][1]:
            (c1, e1), (c2, e2) = hist[-2], hist[-1]
            cmd = c2 - e2 * (c2 - c1) / (e2 - e1)
        else:
            cmd = cmd + err
    return m, cmd


for th0, ph0 in SCANS:
    cmd = th0
    if th0 > 0:
        m, cmd = steer_corrected(th0, ph0)
    else:
        m = np.ones(arr.N)
    aA, gin = arr.solve(ps, m, W)
    vs = (1 + abs(gin)) / (1 - abs(gin))
    grefl = np.sqrt((abs(gin * W) ** 2).sum(axis=1) / (W ** 2).sum())      # power-weighted |Gamma|
    vs_tot = (1 + grefl) / (1 - grefl)
    rec = {"m": m.tolist(), "cmd_theta": float(cmd), "vswr_max_band": float(vs[band].max()),
           "vswr_total_max_band": float(vs_tot[band].max()),
           "vswr_ch_median": float(np.median(vs[band].max(axis=0))),
           "peak_theta": {str(fr): float(peak_theta(arr.pattern(fr, aA[np.argmin(abs(arr.f - fr))], PSRC), ph0)) for fr in sorted(arr.E)},
           "vswr_ch_max": vs[band].max(axis=0).tolist(), "freq": {}}
    for fr in sorted(arr.E):
        k = np.argmin(abs(arr.f - fr))
        G = arr.pattern(fr, aA[k], PSRC)
        st = beam_stats(arr, G)
        rec["freq"][str(fr)] = st
        cache[(th0, ph0, fr)] = G
    cache[(th0, ph0, "vs")] = vs
    out["scans"][f"{th0},{ph0}"] = rec
    s = rec["freq"][str(F0)]
    pk = rec["peak_theta"]
    print(f"scan ({th0:2d},{ph0:3d}) cmd {cmd:5.1f}: peak theta {pk['13.6']:5.1f}/{pk['14.3']:5.1f}/{pk['15.0']:5.1f}  G={s['G']:5.2f} dBi  SLL={s['SLL']:6.1f} dB"
          f"  VSWR: total {rec['vswr_total_max_band']:.2f} | ch median {rec['vswr_ch_median']:.2f} | worst ch {rec['vswr_max_band']:.2f}", flush=True)
json.dump(out, open(os.path.join(RES, f"cross_{shape}{suffix}_summary.json"), "w"))

# ---- u-v maps at F0 for the four main scan states
th, ph = np.radians(arr.th), np.radians(arr.ph)
TT, PP = np.meshgrid(th, ph, indexing="ij")
sel = TT <= np.radians(90)
U, V = (np.sin(TT) * np.cos(PP))[sel], (np.sin(TT) * np.sin(PP))[sel]
tri = Triangulation(U, V)
fig, axs = plt.subplots(1, 4, figsize=(18, 4.6))
for a, sc in zip(axs, MAIN):
    G = cache[(sc[0], sc[1], F0)]
    Gn = np.maximum(G - G.max(), -35)[sel]
    c = a.tricontourf(tri, Gn, levels=np.arange(-35, 1, 2.5), cmap="viridis")
    a.set_aspect("equal"); a.set_xlabel("u = sinθ cosφ"); a.set_ylabel("v = sinθ sinφ")
    st = out["scans"][f"{sc[0]},{sc[1]}"]["freq"][str(F0)]
    a.set_title(f"цель θ={sc[0]}°, φ={sc[1]}°\nмакс. θ={st['theta']:.0f}°, φ={st['phi']:.0f}°, G={st['G']:.1f} дБи")
    t = np.linspace(0, 2 * np.pi, 200); a.plot(np.cos(t), np.sin(t), "w", lw=0.8)
fig.colorbar(c, ax=axs, shrink=0.8, label="норм. КУ, дБ")
plt.savefig(os.path.join(RES, f"FIG_{shape}{suffix}_uv.png"), dpi=110, bbox_inches="tight")

# ---- principal cuts through the beam
fig, axs = plt.subplots(1, 3, figsize=(17, 4.5))
for a, (sc, phic) in zip(axs, [((30, 0), 0), ((30, 90), 90), ((30, 45), 45)]):
    ip = int(round(phic / arr.dph)); ipo = int(round(((phic + 180) % 360) / arr.dph))
    for fr in sorted(arr.E):
        G = cache[(sc[0], sc[1], fr)]
        x = np.concatenate([-arr.th[::-1][arr.th[::-1] <= 90], arr.th[arr.th <= 90]])
        y = np.concatenate([G[:, ipo][::-1][arr.th[::-1] <= 90], G[:, ip][arr.th <= 90]])
        a.plot(x, y, label=f"{fr} ГГц")
    G0 = cache[(0, 0, F0)]
    a.plot(np.concatenate([-arr.th[::-1][arr.th[::-1] <= 90], arr.th[arr.th <= 90]]),
           np.concatenate([G0[:, ipo][::-1][arr.th[::-1] <= 90], G0[:, ip][arr.th <= 90]]), "k:", lw=1, label="нормаль, 14.3")
    a.axvline(sc[0], color="r", ls=":", lw=1); a.set_xlim(-90, 90); a.set_ylim(-15, None); a.grid(True)
    a.set_xlabel(f"θ, град (сечение φ={phic}°)"); a.set_ylabel("реализ. КУ, дБи")
    a.set_title(f"луч 30° в плоскости φ={phic}°"); a.legend(fontsize=8)
plt.tight_layout()
plt.savefig(os.path.join(RES, f"FIG_{shape}{suffix}_cuts.png"), dpi=110)

# ---- active VSWR at the phase-shifter inputs (worst channel)
fig, a = plt.subplots(figsize=(7.5, 4.3))
for sc in MAIN:
    a.plot(arr.f, cache[(sc[0], sc[1], "vs")].max(axis=1), label=f"θ={sc[0]}°, φ={sc[1]}° (худший канал)")
a.axhline(1.25, color="r", ls="--", lw=1); a.axvspan(13.585, 15.015, color="0.92", zorder=0)
a.set_ylim(1, 2); a.grid(True); a.set_xlabel("f, ГГц"); a.set_ylabel("активный КСВН"); a.legend(fontsize=8)
a.set_title(f"{shape}: {arr.N} каналов, КСВН на входах фазовращателей")
plt.tight_layout()
plt.savefig(os.path.join(RES, f"FIG_{shape}{suffix}_vswr.png"), dpi=110)
