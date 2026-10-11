# -*- coding: utf-8 -*-
"""Last probe on the parasitic idea: the stub was simply too long.

Measured: 52 mm -> 1416 MHz, 44 mm -> 1639 MHz. Shorter is higher, so 1850 MHz lands
near 39 mm - below everything swept so far. My original 48 mm came from scaling the
driven arm, but the stub stands on the ground disc, a different environment.
"""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import parrun
parrun.FULL["L_feed"] = 55.9
parrun.FULL["w_arm"] = 4.4
parrun.FULL["alpha_par"] = 0.0
parrun.FULL["x_par_base"] = 24.0
parrun.FULL.pop("x_par_off", None)
B = dict(W_sub=150.0, W_top=120.0)
CASES = [("T_L%d_x46" % L, dict(x_par_base=46.0, L_par=float(L), **B)) for L in (34, 37, 39, 41)]
CASES += [("T_L39_x52", dict(x_par_base=52.0, L_par=39.0, **B)),
          ("T_L39_w10", dict(x_par_base=46.0, L_par=39.0, w_par=1.0, **B)),
          ("T_ctrl",    dict(L_par=0.5, x_par_base=46.0, **B))]
parrun.run_parallel(CASES, Path(r"C:\WORK\antenna_check\cst_run\sweep25"), nworkers=4)
