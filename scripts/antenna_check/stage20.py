# -*- coding: utf-8 -*-
"""Chase the 4th mode: it is born near L_feed 55.9 and sweeps 240 MHz per 0.3 mm.

56.0 -> 2057 MHz, 56.3 -> 2129 MHz, absent at 55.8. Linear back-extrapolation puts
it at 1990 MHz around 55.92 - inside the window where it may not exist at all.
"""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import parrun
CASES = [("H_f%.2f" % v, dict(L_feed=v)) for v in
         (55.85, 55.90, 55.95, 56.05, 56.10, 56.15)]
CASES += [("H_f55.90_w40", dict(L_feed=55.90, w_arm=4.0)),
          ("H_f55.90_w44", dict(L_feed=55.90, w_arm=4.4)),
          ("H_f55.95_lr72", dict(L_feed=55.95, L_return=72.0))]
parrun.run_parallel(CASES, Path(r"C:\WORK\antenna_check\cst_run\sweep20"), nworkers=4)
