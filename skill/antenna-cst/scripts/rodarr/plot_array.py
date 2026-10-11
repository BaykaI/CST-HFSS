"""Plots for the 1x8 array: realized-gain cuts (phi=0 scan plane, phi=90) for broadside and scanned
states, beam direction / gain / SLL summary, and active VSWR of every channel.
usage: python plot_array.py <tag_broadside> <tag_scan>"""
import json, os, sys, re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array"
tags = sys.argv[1:]
data = {t: json.load(open(os.path.join(ROOT, "results", f"array_{t}.json"))) for t in tags}


def fkey(name):
    m = re.search(r"f=([\d.]+)", name)
    return float(m.group(1)) if m else 0


def beam_stats(th, g_db):
    i = int(np.argmax(g_db))
    gmax, thmax = g_db[i], th[i]
    # -3 dB beamwidth
    lvl = gmax - 3
    j = i
    while j > 0 and g_db[j] > lvl: j -= 1
    k = i
    while k < len(g_db) - 1 and g_db[k] > lvl: k += 1
    bw = th[k] - th[j]
    # side-lobe level: highest local max outside the main lobe nulls
    l, r = j, k
    while l > 0 and g_db[l - 1] < g_db[l]: l -= 1
    while r < len(g_db) - 1 and g_db[r + 1] < g_db[r]: r += 1
    side = np.concatenate([g_db[:l], g_db[r + 1:]])
    sll = (side.max() - gmax) if side.size else np.nan
    return thmax, gmax, bw, sll


fig, axes = plt.subplots(1, len(tags), figsize=(6.5 * len(tags), 4.8), squeeze=False)
summary = []
for ax, t in zip(axes[0], tags):
    ffs = sorted(data[t]["ff"], key=fkey)
    for ff in ffs:
        pts = np.array(data[t]["ff"][ff]["0"])
        th, g = pts[:, 0], pts[:, 1]          # CST returns realized gain in dBi
        sel = (th >= -90) & (th <= 90)
        ax.plot(th[sel], g[sel], label=f"{fkey(ff):.3g} GHz")
        thm, gm, bw, sll = beam_stats(th[sel], g[sel])
        summary.append((t, fkey(ff), thm, gm, bw, sll))
    ax.set_xlim(-90, 90); ax.set_ylim(-25, None); ax.grid(True)
    ax.set_xlabel("theta, deg (phi = 0, scan plane)"); ax.set_ylabel("Realized gain, dBi")
    ax.axvline(30, color="k", ls=":", lw=1)
    ax.set_title(t); ax.legend()
plt.tight_layout()
plt.savefig(os.path.join(ROOT, "results", "array_patterns.png"), dpi=110)
print("tag, f, theta_max, G_real, HPBW, SLL")
for s in summary:
    print(f"{s[0]:>10s} {s[1]:6.3f}  {s[2]:6.1f} deg  {s[3]:6.2f} dBi  {s[4]:5.1f} deg  {s[5]:6.1f} dB")

# active reflection per channel (simultaneous excitation => S-parameters listed per port)
fig, axes = plt.subplots(1, len(tags), figsize=(6.5 * len(tags), 4.2), squeeze=False)
for ax, t in zip(axes[0], tags):
    for name, r in sorted(data[t]["s"].items()):
        m = re.match(r".*\\S(\d+)(?:\(1\))?,(?:\d+|.*equal.*)", name)
        if not m:
            continue
        f = np.array(r["f"]); y = np.array([complex(*v) for v in r["y"]])
        g = np.abs(y); vswr = (1 + g) / (1 - np.minimum(g, 0.999))
        ax.plot(f, vswr, label=name.split("\\")[-1])
    ax.axhline(1.25, color="r", ls="--", lw=1); ax.axvspan(13.585, 15.015, color="0.92", zorder=0)
    ax.set_ylim(1, 2); ax.grid(True); ax.set_xlabel("f, GHz"); ax.set_ylabel("active VSWR")
    ax.set_title(t); ax.legend(fontsize=6, ncol=2)
plt.tight_layout()
plt.savefig(os.path.join(ROOT, "results", "array_vswr.png"), dpi=110)
