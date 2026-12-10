# -*- coding: utf-8 -*-
"""Рисунок: FS_c3 (итог 29.11) и C24P_c1 (рамки FR4 + воротник + штыри ⌀2 + медь) по FD: K_стU и ДН по углу места."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt
import el
from pathlib import Path
R = el.ROOT
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.formatter.use_locale": True})
import locale
try: locale.setlocale(locale.LC_NUMERIC, "ru_RU.UTF-8")
except Exception:
    try: locale.setlocale(locale.LC_NUMERIC, "Russian_Russia.1251")
    except Exception: pass
fmt = mt.FuncFormatter(lambda v, p: ("%g" % v).replace(".", ","))
S = [("FS_c3_fd", R / "runs", "было: FS_c3", "#888888", "--"), ("C24P_c1_fd", R / "fdcheck", "стало: рамки + воротник", "#1f5fbf", "-")]
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
for t, root, lab, c, ls in S:
    d = np.load(R / "fdcheck" / t / "res.npz") if t != "FS_c3_fd" else np.load(R / "fdcheck" / "FS_c3_fd" / "res.npz")
    f, s = d["f"], d["s11"]; g = np.abs(s); K = (1 + g) / (1 - g)
    ax[0].plot(f * 1000, K, ls, color=c, label=lab)
    r = el.el(t, root)
    for k, fr in ((1, "0.920"), (2, "1.795")):
        ax[k].plot(r[fr]["e"], r[fr]["curve"], ls, color=c, label=lab)
for b in ((880, 960), (1710, 1880)):
    ax[0].axvspan(*b, color="#e8f0e0", zorder=0)
ax[0].axhline(1.5, color="r", lw=0.8)
ax[0].set(xlim=(800, 2000), ylim=(1, 3), xlabel="f, МГц", ylabel="K_стU", title="K_стU (FD)")
for k, nm in ((1, "920 МГц"), (2, "1795 МГц")):
    ax[k].axvline(0, color="k", lw=0.6)
    ax[k].set(xlim=(-90, 90), ylim=(-15, 5), xlabel="угол места, град (0 = горизонт, + вверх)",
              ylabel="КУ средний по азимуту, дБи", title="ДН по углу места, " + nm)
for a in ax:
    a.grid(alpha=0.3); a.legend(loc="lower center" if a is not ax[0] else "upper right")
    a.xaxis.set_major_formatter(fmt); a.yaxis.set_major_formatter(fmt)
fig.tight_layout()
out = R / "c24" / "было_стало_рамки_воротник.png"
fig.savefig(out, dpi=130)
print(out)
