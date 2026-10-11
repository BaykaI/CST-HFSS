# -*- coding: utf-8 -*-
"""First series on the two-resonator topology: parasitic grounded arm length + angle."""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import parrun
parrun.FULL["L_feed"] = 55.9
parrun.FULL["w_arm"] = 4.4
CASES = [("P_L%d" % L, dict(L_par=float(L))) for L in (38, 42, 45, 48, 51, 54)]
CASES += [("P_a30", dict(alpha_par=30.0)), ("P_a40", dict(alpha_par=40.0)),
          ("P_w15", dict(w_par=1.5)), ("P_w40", dict(w_par=4.0)),
          ("P_none", dict(L_par=0.5))]
parrun.run_parallel(CASES, Path(r"C:\WORK\antenna_check\cst_run\sweep21"), nworkers=4)
