# -*- coding: utf-8 -*-
"""Полные разрезы ДН (E/H) из готового проекта runs/<tag> + картинка полярных ДН на 0,5/1/2/3/4 ГГц."""
import sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, r"C:\WORK\viv12kv")
import vivlib as V

tag = sys.argv[1]
d = V.ROOT / "runs" / tag
for lk in d.rglob("*.lok"):
    lk.unlink()
import json, os
if (d / "ff.txt").exists() and len(sys.argv) > 2:
    eff, pat = {}, {}
    for line in open(d / "ff.txt"):
        a = line.replace(",", ".").split()
        if a[0] == "E": eff[a[1]] = (float(a[2]), float(a[3]))
        elif a[0] == "P": pat["%s_%s" % (a[1], a[2])] = [float(x) for x in a[3:]]
else:
    de = V.start_de()
    prj = de.open_project(str(d / (tag + ".cst")))
    eff, pat = V.farfield(prj, d)
    prj.close()
    de.close()
np.savez(d / "patterns.npz", th=np.array(V.TH), **{"p" + k.replace(".", "_"): np.array(v) for k, v in pat.items()})
TH = np.radians(np.array(V.TH))
fig, axs = plt.subplots(1, 2, subplot_kw=dict(projection="polar"), figsize=(14, 8))
for ax, ph, nm in ((axs[0], 0, "E-плоскость (плоскость лап)"), (axs[1], 90, "H-плоскость")):
    for f in (0.5, 1.0, 2.0, 3.0, 4.0):
        g = np.array(pat["%g_%d" % (f, ph)])
        th = np.concatenate([-TH[::-1], TH[1:]])
        gg = np.concatenate([g[::-1], g[1:]])
        ax.plot(th, np.maximum(gg, -20), lw=1.3, label="%g ГГц (ось %.1f дБи)" % (f, g[0]))
    ax.set_theta_zero_location("N")
    ax.set_rlim(-20, 14)
    ax.set_title(nm, pad=14)
    ax.legend(fontsize=8, loc="upper center", bbox_to_anchor=(0.5, -0.06), ncol=2)
fig.suptitle("Реализованное усиление, дБи (%s)" % tag)
fig.tight_layout()
fig.savefig(V.ROOT / "report" / ("ДН_%s.png" % tag), dpi=110, bbox_inches="tight")
for f in V.FF:
    print("%5.2f ГГц: ось %.1f дБи, КПД изл %.2f" % (f, pat["%g_0" % f][0], eff["%g" % f][0]))
