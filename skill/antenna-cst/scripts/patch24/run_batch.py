# -*- coding: utf-8 -*-
"""Пакетный расчёт вариантов в ОДНОМ своём экземпляре CST.

  run_batch.py <designs.json>
designs.json: [[tag, {параметры}, "coarse"|"fine"], ...]
Каждый вариант строится с нуля (полный набор параметров), считается, выгружается;
сводка дописывается в runs/all.jsonl и печатается в журнал."""
import json
import sys
import time
import traceback
from pathlib import Path

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

designs = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
ALL = pl.ROOT / "runs" / "all.jsonl"


def log(*a):
    print(*a, flush=True)


de = pl.start_de()
log("CST pid", de.pid())
for tag, P, mk in designs:
    mesh = pl.MESH_FINE if mk == "fine" else pl.MESH_COARSE
    t0 = time.time()
    try:
        m = pl.run_design(de, P, tag, mesh=mesh, log=log)
        log(pl.summary_line(tag, m))
        with open(ALL, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(dict(tag=tag, P=P, mesh=mk, vswr_max=m["vswr_max"], f_vswr_min=m["f_vswr_min"],
                                     vswr_at=m["vswr_at"],
                                     ell_min=m["ell_min"], ell_bs_min=m["ell_bs_min"],
                                     ell_cone=m["ell_min_cone"], ell_bs=m["ell_broadside"],
                                     hpbw=m["hpbw"], g=m["grhcp_bs_dbi"], eff=m["eff_tot"],
                                     t=m["t_min"], solver=m["solver"]), ensure_ascii=False) + "\n")
    except Exception as e:
        log("ОТКАЗ", tag, repr(e))
        traceback.print_exc()
        if not de.is_connected():
            log("перезапуск CST")
            de = pl.start_de()
    log("  (%.1f мин всего)" % ((time.time() - t0) / 60))
log("DONE")
