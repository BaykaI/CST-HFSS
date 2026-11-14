# -*- coding: utf-8 -*-
"""Пробный расчёт базового варианта: время, имена в дереве, сверка круговой поляризации с CST."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core
import cst.results as cr

tag = sys.argv[1] if len(sys.argv) > 1 else "base"
P = {k: float(v) for k, v in (a.split("=", 1) for a in sys.argv[2:])}
M = core.Model(tag, "coarse", P)
m = M.evaluate(P, save_npz=core.W / "work" / (tag + "_ff.npz"), cp_check=True)
core.log(core.brief(m), M.logf)
m3 = cr.ProjectFile(str(M.path), allow_interactive=True).get_3d()
names = m3.get_tree_items()
core.log("дерево: " + "; ".join(n for n in names if "Farfield" in n or "S-Param" in n or "Port" in n)[:2000], M.logf)
# сверка с CST: круговые составляющие и осевое отношение
for fq in (2.45,):
    Et, Ep, cal, _ = m["_ff"][fq]
    cp = m["_cp"][fq]
    ER, EL = core.cp_parts(Et, Ep)
    if cp is not None and len(cp):
        cl = cp[:, 0].reshape(Et.shape)
        crr = cp[:, 1].reshape(Et.shape)
        ar = cp[:, 2].reshape(Et.shape)
        for (it, ip) in ((0, 0), (5, 0), (9, 18), (9, 0), (9, 9)):
            core.log("th=%g ph=%g  |ER| %.4g |EL| %.4g  CST right %.4g left %.4g AR_CST %.4g  AR_мой %.3f дБ"
                     % (core.TH[it], core.PH[ip], abs(ER[it, ip]), abs(EL[it, ip]), crr[it, ip], cl[it, ip],
                        ar[it, ip], 20 * np.log10((abs(ER[it, ip]) + abs(EL[it, ip])) /
                                                  abs(abs(ER[it, ip]) - abs(EL[it, ip])))), M.logf)
    else:
        core.log("CST circular lists не получены", M.logf)
    core.log("Et(0,0)=%s Ep(0,0)=%s" % (Et[0, 0], Ep[0, 0]), M.logf)
m.pop("_ff", None)
m.pop("_cp", None)
(core.W / "work" / (tag + ".json")).write_text(json.dumps(m, default=str, indent=1), encoding="utf-8")
M.close()
core.log("DONE", M.logf)
