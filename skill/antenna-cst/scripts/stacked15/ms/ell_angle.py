# -*- coding: utf-8 -*-
"""Коэффициент эллиптичности по углу θ в сечениях φ = 0° и 90° (новая конструкция)."""
import json, sys, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
src = sys.argv[1] if len(sys.argv) > 1 else r"C:\WORK\stacked15\ms\ff_final3.json"
out = sys.argv[2] if len(sys.argv) > 2 else r"C:\WORK\stacked15\ms\Эллиптичность_по_углу.png"
d = json.load(open(src))
FR = [("4.9", "k-", 1.2), ("5", "k-", 2.0), ("5.1", "k--", 1.2)]
fig, ax = plt.subplots(1, 2, figsize=(13, 4.4))
for j, p0 in enumerate((0, 90)):
    x = ax[j]
    for k, st, lw in FR:
        v = d[k]; pts = v["pts"]; L = np.sqrt(np.array(v["L"])); R = np.sqrt(np.array(v["R"]))
        kk = np.abs(R - L) / (R + L)
        a = sorted([(t, kk[i]) for i, (t, p) in enumerate(pts) if p == p0 or t == 0] +
                   [(-t, kk[i]) for i, (t, p) in enumerate(pts) if p == p0 + 180 and t > 0])
        th = np.array([q[0] for q in a]); y = np.array([q[1] for q in a])
        m = abs(th) <= 90
        mk = {"4.9": "o", "5": None, "5.1": None}[k]
        x.plot(th[m], y[m], st, lw=lw, marker=mk, markevery=6, mfc="w", ms=4, label="%s ГГц" % ("%.1f" % float(k)).replace(".", ","))
    x.axhline(0.7, color="0.4", ls=":", lw=1.2)
    x.axvspan(-30, 30, color="0.93")
    x.set_xlim(-90, 90); x.set_xticks(range(-90, 91, 15)); x.set_ylim(0, 1.02); x.grid(alpha=.3)
    x.set(xlabel="θ, град", ylabel="Коэффициент эллиптичности",
          title="Сечение φ = %d° (θ<0 — φ = %d°); серым — конус ±30°" % (p0, p0 + 180))
    x.legend(loc="lower center", fontsize=9)
plt.tight_layout()
plt.savefig(out, dpi=130)
