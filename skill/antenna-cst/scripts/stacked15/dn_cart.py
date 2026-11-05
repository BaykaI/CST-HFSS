# -*- coding: utf-8 -*-
import json, sys, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
d = json.load(open(sys.argv[1])); out = sys.argv[2]; FR = sys.argv[3].split(","); title = sys.argv[4]
def cut(v, p0, comp):
    pts = v["pts"]; g = np.array(v[comp])
    a = [(t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 or t == 0] + [(-t, g[i]) for i, (t, p) in enumerate(pts) if p == p0 + 180 and t > 0]
    a = np.array(sorted(a)); return a[:, 0], 10 * np.log10(np.maximum(a[:, 1], 1e-4))
fig, ax = plt.subplots(len(FR), 2, figsize=(13, 3.3 * len(FR)), squeeze=False)
for i, k in enumerate(FR):
    v = d[k]
    for j, p0 in enumerate((0, 90)):
        x = ax[i, j]
        th, gl = cut(v, p0, "L"); _, gr = cut(v, p0, "R")
        x.plot(th, gl, "k-", lw=1.6, label="LHCP (основная)"); x.plot(th, gr, "k--", lw=1.2, label="RHCP (кросс)")
        x.set_xlim(-180, 180); x.set_xticks(range(-180, 181, 30)); x.set_ylim(-30, 10); x.grid(alpha=.3)
        x.set(xlabel="θ, град", ylabel="Реализованный КУ, дБи", title="%s ГГц, сечение φ = %d° (θ<0 — φ = %d°)" % (k.replace(".", ","), p0, p0 + 180))
        x.legend(fontsize=8, loc="lower center")
fig.suptitle(title); plt.tight_layout(); plt.savefig(out, dpi=120)
