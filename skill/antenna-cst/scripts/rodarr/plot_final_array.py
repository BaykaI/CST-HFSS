"""Final 1x8 array figures (Russian labels): scan-plane patterns (broadside vs 30 deg) and
active VSWR of all 8 channels (measured at the phase shifter inputs)."""
import json, os, re
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array\results"
bs = json.load(open(os.path.join(ROOT, "array_final_bs.json")))
sc = json.load(open(os.path.join(ROOT, "array_final_30.json")))


def fkey(n):
    return float(re.search(r"f=([\d.]+)", n).group(1))


def cut(d, ff, phi="0"):
    p = np.array(d["ff"][ff][phi]); s = (p[:, 0] >= -90) & (p[:, 0] <= 90)
    return p[s, 0], p[s, 1]


def stats(th, g):
    i = int(np.argmax(g))
    # parabolic refinement of the peak
    if 0 < i < len(g) - 1:
        a, b, c = g[i - 1], g[i], g[i + 1]
        dth = 0.5 * (a - c) / (a - 2 * b + c) * (th[1] - th[0])
    else:
        dth = 0
    gm = g[i]
    j = i
    while j > 0 and g[j] > gm - 3: j -= 1
    k = i
    while k < len(g) - 1 and g[k] > gm - 3: k += 1
    l, r = j, k
    while l > 0 and g[l - 1] < g[l]: l -= 1
    while r < len(g) - 1 and g[r + 1] < g[r]: r += 1
    side = np.concatenate([g[:l], g[r + 1:]])
    return th[i] + dth, gm, th[k] - th[j], side.max() - gm


fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
rows = []
for d, name, a in ((bs, "Нормаль (все фазовращатели m=+1)", ax[0]), (sc, "Сканирование 30° (состояния памяти m1…m8)", ax[1])):
    for ff in sorted(d["ff"], key=fkey):
        th, g = cut(d, ff)
        a.plot(th, g, label=f"{fkey(ff):.1f} ГГц")
        rows.append((name.split(" ")[0], fkey(ff)) + stats(th, g))
    a.set_title(name); a.set_xlim(-90, 90); a.set_ylim(-20, 20); a.grid(True)
    a.set_xlabel("θ, град (φ = 0°, плоскость сканирования)"); a.set_ylabel("Реализованный КУ, дБи")
    a.axvline(30, color="k", ls=":", lw=1); a.legend()
plt.tight_layout()
plt.savefig(os.path.join(ROOT, "FIG3_array_patterns.png"), dpi=120)

fig, ax = plt.subplots(1, 2, figsize=(13, 4.3))
for d, name, a in ((bs, "Активный КСВН каналов: нормаль", ax[0]), (sc, "Активный КСВН каналов: 30°", ax[1])):
    for n in range(1, 9):
        r = d["s"][f"1D Results\\S-Parameters\\S{n},equal"]
        f = np.array(r["f"]); gam = np.abs([complex(*v) for v in r["y"]])
        a.plot(f, (1 + gam) / (1 - gam), label=f"канал {n}")
    a.axhline(1.25, color="r", ls="--", lw=1); a.axvspan(13.585, 15.015, color="0.92", zorder=0)
    a.set_ylim(1, 1.8); a.grid(True); a.set_xlabel("f, ГГц"); a.set_ylabel("КСВН"); a.set_title(name)
    a.legend(fontsize=7, ncol=2)
plt.tight_layout()
plt.savefig(os.path.join(ROOT, "FIG4_array_vswr.png"), dpi=120)

print("case, f, theta_max, G, HPBW, SLL")
for r in rows:
    print(f"{r[0]:>14s} {r[1]:5.1f} ГГц  θmax={r[2]:5.1f}°  G={r[3]:5.2f} дБи  2θ0.5={r[4]:4.1f}°  УБЛ={r[5]:5.1f} дБ")
for d, nm in ((bs, "bs"), (sc, "30")):
    w = []
    for n in range(1, 9):
        r = d["s"][f"1D Results\\S-Parameters\\S{n},equal"]
        f = np.array(r["f"]); gam = np.abs([complex(*v) for v in r["y"]]); b = (f >= 13.585) & (f <= 15.015)
        w.append(((1 + gam[b]) / (1 - gam[b])).max())
    print(nm, "max VSWR per channel in band:", " ".join(f"{v:.2f}" for v in w))
