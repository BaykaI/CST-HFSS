# -*- coding: utf-8 -*-
"""Parasitic stub attached to the BASE ground disc, not to the CPW return arm.

Take 2 attached it to the return arm, which carries the low-band current: the upper
band improved by 0.06 but the low band lost 1.1. Moving the foot to the base keeps it
off that current path; coupling is then set by x_par_base alone.
"""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import parrun
parrun.FULL["L_feed"] = 55.9
parrun.FULL["w_arm"] = 4.4
parrun.FULL["x_par_base"] = 24.0
parrun.FULL["alpha_par"] = 0.0
parrun.FULL.pop("x_par_off", None)
CASES = [("R_x%d_L%d" % (x, L), dict(x_par_base=float(x), L_par=float(L)))
         for x in (16, 24, 32) for L in (42, 48, 54)]
CASES.append(("R_none", dict(L_par=0.5, x_par_base=24.0)))
parrun.run_parallel(CASES, Path(r"C:\WORK\antenna_check\cst_run\sweep23"), nworkers=4)
