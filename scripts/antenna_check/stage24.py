# -*- coding: utf-8 -*-
"""Wider board so the parasitic stub has room away from the driven arm.

On 120 mm the stub always sat on working current: on the return arm it killed the low
band, on the base disc it detuned it (900 -> 970 MHz). Widening moves it clear.
Controls first: the wider board alone retunes the antenna, so its own baseline must be
measured before any stub result can be read.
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
NO_STUB = dict(L_par=0.5)
CASES = [
    ("W120_ctrl", dict(W_sub=120.0, W_top=95.0,  **NO_STUB)),
    ("W135_ctrl", dict(W_sub=135.0, W_top=110.0, **NO_STUB)),
    ("W150_ctrl", dict(W_sub=150.0, W_top=120.0, **NO_STUB)),
]
for x in (40, 46, 52):
    for L in (44, 48, 52):
        CASES.append(("W150_x%d_L%d" % (x, L),
                      dict(W_sub=150.0, W_top=120.0, x_par_base=float(x), L_par=float(L))))
parrun.run_parallel(CASES, Path(r"C:\WORK\antenna_check\cst_run\sweep24"), nworkers=4)
