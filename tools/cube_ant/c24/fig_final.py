# -*- coding: utf-8 -*-
"""Итог этапа «луч к горизонту» по FD: FS_c3 (без колпака) и три варианта под колпаком PETG: K_стU, ДН по углу места
(920, 1795 МГц), КУ у горизонта по частотам."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import el
R = el.ROOT
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
fmt = mt.FuncFormatter(lambda v, p: ("%g" % v).replace(".", ","))
S = [("FS_c3_fd", "FS_c3 без колпака (пакет 29.11)", "#999999", "--"),
     ("C24U_c1_fd", "1) колпак", "#2a9d3a", "-"),
     ("C24W_skn_c3_fd", "1а) колпак + юбка PETG (без воротника)", "#e08a00", "-"),
     ("C24V_col_c1_fd", "2) колпак + воротник", "#1f5fbf", "-"),
     ("C24V_sk_c3_fd", "3) колпак + воротник + юбка PETG", "#c0392b", "-")]
S = [s for s in S if (R / "fdcheck" / s[0] / "res.npz").exists()]
fig, ax = plt.subplots(2, 2, figsize=(14, 9))
ax = ax.ravel()
rows = []
for t, lab, c, ls in S:
    d = np.load(R / "fdcheck" / t / "res.npz")
    f, s = d["f"], d["s11"]; g = np.abs(s); K = (1 + g) / (1 - g)
    ax[0].plot(f * 1000, K, ls, color=c, label=lab)
    r = el.el(t, R / "fdcheck") if t != "FS_c3_fd" else el.el(t, R / "runs")
    for k, fr in ((1, "0.920"), (2, "1.795")):
        ax[k].plot(r[fr]["e"], r[fr]["curve"], ls, color=c, label=lab)
    fs = sorted(r)
    for part, lb in ((fs[:3], lab), (fs[3:], None)):
        ax[3].plot([float(x) * 1000 for x in part], [r[x]["g0"] for x in part], ls + "o", color=c, label=lb)
    rows.append((lab, [r[x]["g0"] for x in fs], [r[x]["e_max"] for x in fs]))
for b in ((880, 960), (1710, 1880)):
    ax[0].axvspan(*b, color="#e8f0e0", zorder=0)
ax[0].axhline(1.5, color="r", lw=0.8)
ax[0].set(xlim=(800, 2000), ylim=(1, 3), xlabel="f, МГц", ylabel="K_стU", title="K_стU")
for k, nm in ((1, "920 МГц"), (2, "1795 МГц")):
    ax[k].axvline(0, color="k", lw=0.6)
    ax[k].set(xlim=(-90, 90), ylim=(-15, 5), xlabel="угол места, град (0 = горизонт, + вверх)",
              ylabel="КУ средний по азимуту, дБи", title="ДН по углу места, " + nm)
ax[3].set(xlabel="f, МГц", ylabel="КУ у горизонта, дБи", title="КУ у горизонта (средний по азимуту, с рассогласованием)")
for a in ax:
    a.grid(alpha=0.3); a.legend(fontsize=8)
    a.xaxis.set_major_formatter(fmt); a.yaxis.set_major_formatter(fmt)
fig.tight_layout()
out = R / "c24" / "итог_луч_к_горизонту.png"
fig.savefig(out, dpi=120)
for lab, g, e in rows:
    print("%-36s" % lab, " ".join("%+.1f" % x for x in g), "|", " ".join("%+d" % x for x in e))
print(out)
