# -*- coding: utf-8 -*-
"""w_arm has not saturated: push it and combine with the other working levers."""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
def case(name, **kw):
    p = dict(W_sub=120, W_top=95, H_total=95, L_return=72, alpha_return=44,
             L_ground_h=6, gap_cpw=0.9, L_arm=34, alpha_arm=35, w_arm=2.6)
    p.update(kw)
    z_sh = p["L_return"]*math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z_sh + 3.0), 1)
    return (name, p)
CASES = [case("w3.2", w_arm=3.2), case("w4.0", w_arm=4.0), case("w5.0", w_arm=5.0),
         case("w2.6_cross5", L_cross=5), case("w3.2_cross5", w_arm=3.2, L_cross=5),
         case("w2.6_lr70", L_return=70), case("w2.6_lr74", L_return=74),
         case("w2.6_gap1.2", gap_cpw=1.2), case("w3.2_lr74", w_arm=3.2, L_return=74)]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep8"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
