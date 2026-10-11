# -*- coding: utf-8 -*-
"""Один расчёт в своей копии исходного проекта.
  run_case.py <tag> '<json-спецификация>'
Спецификация: {"lossy":bool, "t":0.035, "pads":bool, "standoffs":"nylon"|"metal"|null, "smapads":bool,
               "ff":bool, "fine":bool, "params":{...}}
Результат: runs/<tag>/<tag>.cst (с результатами), s11.npz, ff.npz (если ff), metrics.json, info.json."""
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L
import p50extra as X

tag = sys.argv[1]
S = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
p = L.copy_src(tag)
d = p.parent
log = open(d / "run.log", "w", encoding="utf-8")


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True); log.write(s + "\n"); log.flush()


t0 = time.time()
de = L.start_de()
try:
    prj = de.open_project(str(p))
    H = prj.model3d.add_to_history
    newp = dict(X.EXTRA_PARAMS) if (S.get("lossy") or S.get("pads") or S.get("standoffs") or S.get("smapads")) else {}
    newp.update({k: v for k, v in S.get("params", {}).items()})
    if "t" in S:
        newp["t"] = S["t"]; newp["t_"] = S["t"]
    if newp:
        L.store_params(prj, newp, rebuild=False)
    items = []
    if S.get("ff"):
        items += L.ff_monitors_code([f for f in L.FF_FREQS if f not in (5.0, 5.5, 6.0)])
    metal = "PEC"
    if S.get("lossy"):
        lz = L.LOSSY
        if S.get("fr4") == "kappa":          # tg -> постоянная проводимость на 5,5 ГГц (без дисперсионной подгонки в TD)
            lz = [(c, k.replace('.TanDModel "ConstTanD"', '.TanDModel "ConstKappa"')) for c, k in lz]
        items += lz; metal = "Cu_lossy"
    if S.get("pads"):
        items += X.pads_history(metal)
    if S.get("standoffs"):
        items += X.standoffs_history(S["standoffs"], metal)
    if S.get("smapads"):
        items += X.smapads_history(metal)
    if S.get("fine"):
        items += X.fine_mesh_history(S.get("spw", 20), S.get("spb", 30))
    if S.get("port"):
        items += X.port_history(*S["port"])
    for cap, code in items:
        H(cap, code)
    L.store_params(prj, newp, rebuild=True)
    prj.save()
    L.vba(prj, L.info_vba(d / "info.txt"), 300)
    inf = L.read_info(d / "info.txt")
    L.save_json(d / "info.json", inf)
    say(tag, "тел", inf["n_shapes"], "параметров", inf["n_params"], "пунктов добавлено", len(items))
    st, dt = L.solve(prj, d)
    say(tag, "решатель:", st, "%.1f мин" % (dt / 60))
    prj.save()
    f, s11 = L.read_s11(p)
    v = L.vswr(s11)
    np.savez(d / "s11.npz", f=f, s11=s11)
    m = dict(tag=tag, spec=S, solver=st, t_min=dt / 60, vswr_max=L.band_max(f, v),
             vswr_at={"%.2f" % fc: float(np.interp(fc, f, v)) for fc in (5.0, 5.25, 5.5, 5.75, 6.0)},
             f_min=[float(f[i]) for i in range(1, len(v) - 1) if v[i] < v[i - 1] and v[i] <= v[i + 1]],
             n_shapes=inf["n_shapes"], n_params=inf["n_params"])
    # полоса КСВН <= 1,3 / 1,5 / 2 вокруг центра
    for lim in (1.3, 1.5, 2.0):
        ok = v <= lim
        i0 = int(np.argmin(np.abs(f - 5.5)))
        if ok[i0]:
            i1 = i0
            while i1 > 0 and ok[i1 - 1]:
                i1 -= 1
            i2 = i0
            while i2 < len(f) - 1 and ok[i2 + 1]:
                i2 += 1
            m["band_%g" % lim] = [float(f[i1]), float(f[i2])]
    if S.get("ff"):
        ff, grid, cuts = L.export_ff(prj, d, L.FF_FREQS)
        fm = L.ff_metrics(ff, grid, cuts)
        np.savez(d / "ff.npz", freqs=np.array(L.FF_FREQS), grid=np.array(grid), cuts=np.array(cuts),
                 **{"%s_%g" % (k, fr): fm[fr][k] for fr in fm for k in ("G", "Gt", "Gp", "Gx", "Gy")},
                 Et=np.array([ff[fr]["Et"] for fr in L.FF_FREQS]), Ep=np.array([ff[fr]["Ep"] for fr in L.FF_FREQS]))
        m["ff"] = {"%g" % fr: dict(gmax_dbi=fm[fr]["gmax_dbi"], gz_dbi=fm[fr]["gz_dbi"], dir_max=fm[fr]["dir_max"],
                                   rad=fm[fr]["rad"], tot=fm[fr]["tot"]) for fr in fm}
        say(tag, "ДН выгружены")
    L.save_json(d / "metrics.json", m)
    say(tag, "КСВН макс в 5-6 ГГц %.3f" % m["vswr_max"], "минимумы", ["%.3f" % x for x in m["f_min"]],
        "полоса1.3", m.get("band_1.3"), "%.1f мин всего" % ((time.time() - t0) / 60))
    prj.close()
except Exception as e:
    say("ОШИБКА", tag, repr(e)[:500])
    raise
finally:
    de.close()
