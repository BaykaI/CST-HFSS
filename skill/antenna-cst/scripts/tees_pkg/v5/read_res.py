# -*- coding: utf-8 -*-
"""Чтение S-матрицы 4x4 из результатов итогового проекта (копия tee5_final) без запуска CST -> sp.npz + сводка."""
import json
from pathlib import Path

import numpy as np
import cst.results as cr

W = Path(r"C:\WORK\tees_pkg\v5")
PRJ = W / "work" / "tee5_src.cst"
BAND = (13.6, 14.4)

pf = cr.ProjectFile(str(PRJ), allow_interactive=False)
r3 = pf.get_3d()
items = r3.get_tree_items()
sp_items = [t for t in items if t.startswith("1D Results\\S-Parameters\\")]
print(sp_items)
S = {}
f = None
for i in range(1, 5):
    for j in range(1, 5):
        it = r3.get_result_item("1D Results\\S-Parameters\\S%d,%d" % (i, j))
        x = np.array(it.get_xdata(), float)
        y = np.array(it.get_ydata(), complex)
        if f is None:
            f = x
        assert np.allclose(f, x)
        S["S%d%d" % (i, j)] = y
np.savez(W / "sp.npz", f=f, **S)
sel = (f >= BAND[0] - 1e-9) & (f <= BAND[1] + 1e-9)
vs = lambda s: (1 + abs(s)) / (1 - abs(s))
db = lambda s: 20 * np.log10(abs(s))
out = {"n_freq": int(len(f)), "f_range": [float(f.min()), float(f.max())], "n_band": int(sel.sum())}
for k in range(1, 5):
    v = vs(S["S%d%d" % (k, k)][sel])
    out["vswr%d" % k] = [round(float(v.max()), 6), round(float(v.min()), 6)]
for src in (1, 2):
    for dst in (3, 4):
        d = db(S["S%d%d" % (dst, src)][sel])
        out["S%d%d_dB" % (dst, src)] = [round(float(d.min()), 3), round(float(d.max()), 3)]
    ph = np.angle(S["S3%d" % src][sel] / S["S4%d" % src][sel], deg=True)
    out["dphi_%d" % src] = [round(float(np.abs(ph).min()), 2), round(float(np.abs(ph).max()), 2)]
    out["imbal_%d" % src] = round(float(np.max(np.abs(db(S["S3%d" % src][sel]) - db(S["S4%d" % src][sel])))), 4)
out["S21_dB_max"] = round(float(db(S["S21"][sel]).max()), 1)
out["S43_dB_max"] = round(float(db(S["S43"][sel]).max()), 1)
out["recip_max"] = float(max(np.max(np.abs(S["S%d%d" % (i, j)] - S["S%d%d" % (j, i)])) for i in range(1, 5) for j in range(1, 5)))
# потери (PEC - должны быть ~0): 1 - сумма |Sij|^2 по столбцу
out["unitarity_max_dev"] = float(max(np.max(np.abs(1 - sum(np.abs(S["S%d%d" % (i, j)][sel]) ** 2 for i in range(1, 5)))) for j in range(1, 5)))
print(json.dumps(out, ensure_ascii=False, indent=1))
(W / "summary.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
