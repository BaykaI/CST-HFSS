# -*- coding: utf-8 -*-
"""Расчёт одного варианта в своей копии проекта и выгрузка результатов.
  run_case.py <tag> [<tag2> ...]     (рецепты - recipes.py; результаты - runs/<tag>/metrics.json, data.npz, проект с результатами)
Признак окончания - runs/<tag>/done.txt"""
import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\prod\patch22")
import p22lib as L
import recipes as R


def run(de, tag):
    d = L.RUNS / tag
    newp, H, over, full = R.recipe(tag)
    dst = L.copy_project(L.SRC, tag)
    log = open(d / "log.txt", "w", encoding="utf-8")

    def lg(*a):
        s = " ".join(str(x) for x in a); print(tag, s, flush=True); log.write(s + "\n"); log.flush()

    prj = de.open_project(str(dst))
    try:
        if newp:
            L.V(prj, "\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in newp.items()), 600)
        for cap, code in H:
            prj.model3d.add_to_history(cap, code)
        if over:
            L.V(prj, "\n".join('  StoreParameter "%s", "%s"' % (k, repr(float(v))) for k, v in over.items()) +
                "\n  RebuildOnParametricChange False, False", 1200)
        prj.save()
        sol = L.solids_info(prj, str(d / "solids.txt"))
        par = L.params(prj, str(d / "params.txt"))
        lg("тел:", len(sol), "параметров:", len(par), "переопр.:", over)
        st, dt = L.solve(prj, d, timeout=10800)
        prj.save()
        lg("решатель:", st, "%.1f мин" % (dt / 60))
        f, s11 = L.read_1d(dst, "1D Results\\S-Parameters\\S1,1")
        v = L.vswr(s11)
        band = (f >= 2.2 - 1e-9) & (f <= 2.9 + 1e-9)
        m = dict(tag=tag, solver=st, t_min=dt / 60, vswr_max=float(v[band].max()), f_vswr_max=float(f[band][np.argmax(v[band])]),
                 n_solids=len(sol), n_params=len(par), over=over)
        lg("КСВН макс. 2,2-2,9: %.3f на %.3f ГГц" % (m["vswr_max"], m["f_vswr_max"]))
        out = dict(f=f, s11=s11)
        np.savez(d / "data.npz", **out)
        (d / "metrics.json").write_text(json.dumps(m, ensure_ascii=False, indent=1), encoding="utf-8")
        prj.save()
    finally:
        try:
            prj.close()
        except Exception:
            pass
        log.close()


if __name__ == "__main__":
    de = L.start_de()
    for tag in sys.argv[1:]:
        try:
            run(de, tag)
            (L.RUNS / tag / "done.txt").write_text("ok", encoding="utf-8")
        except Exception:
            tb = traceback.format_exc()
            print(tb, flush=True)
            (L.RUNS / tag).mkdir(parents=True, exist_ok=True)
            (L.RUNS / tag / "done.txt").write_text("ERR\n" + tb, encoding="utf-8")
            try:
                de.close()
            except Exception:
                pass
            de = L.start_de()
    de.close()
