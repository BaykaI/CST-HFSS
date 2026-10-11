# -*- coding: utf-8 -*-
"""Повторная выгрузка дальнего поля из уже посчитанного проекта runs/<tag> (если run_case прервался после решателя).
  ff_export.py <tag>"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L

tag = sys.argv[1]
d = L.RUNS / tag
for lok in d.rglob("*.lok"):
    lok.unlink()
p = d / (tag + ".cst")
f, s11 = L.read_s11(p)
v = L.vswr(s11)
np.savez(d / "s11.npz", f=f, s11=s11)
de = L.start_de()
try:
    prj = de.open_project(str(p))
    ff, grid, cuts = L.export_ff(prj, d, L.FF_FREQS)
    fm = L.ff_metrics(ff, grid, cuts)
    np.savez(d / "ff.npz", freqs=np.array(L.FF_FREQS), grid=np.array(grid), cuts=np.array(cuts),
             **{"%s_%g" % (k, fr): fm[fr][k] for fr in fm for k in ("G", "Gt", "Gp", "Gx", "Gy")},
             Et=np.array([ff[fr]["Et"] for fr in L.FF_FREQS]), Ep=np.array([ff[fr]["Ep"] for fr in L.FF_FREQS]))
    inf = json.load(open(d / "info.json", encoding="utf-8"))
    m = dict(tag=tag, spec=json.loads((d / "spec.json").read_text(encoding="utf-8")) if (d / "spec.json").exists() else {},
             solver="(из сохранённого проекта)", vswr_max=L.band_max(f, v),
             vswr_at={"%.2f" % fc: float(np.interp(fc, f, v)) for fc in (5.0, 5.25, 5.5, 5.75, 6.0)},
             f_min=[float(f[i]) for i in range(1, len(v) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1]],
             n_shapes=inf["n_shapes"], n_params=inf["n_params"],
             ff={"%g" % fr: dict(gmax_dbi=fm[fr]["gmax_dbi"], gz_dbi=fm[fr]["gz_dbi"], dir_max=fm[fr]["dir_max"],
                                 rad=fm[fr]["rad"], tot=fm[fr]["tot"]) for fr in fm})
    L.save_json(d / "metrics.json", m)
    print(tag, "ДН выгружены, КСВН макс %.3f" % m["vswr_max"], flush=True)
    prj.close()
finally:
    de.close()
