# -*- coding: utf-8 -*-
"""w_arm optimum is between 4.0 and 5.0; low band is now the binding side."""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
def case(name, **kw):
    p = dict(W_sub=120, W_top=95, H_total=95, L_return=72, alpha_return=44,
             L_ground_h=6, gap_cpw=0.9, L_arm=34, alpha_arm=35, w_arm=4.0)
    p.update(kw)
    z_sh = p["L_return"]*math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z_sh + 3.0), 1)
    return (name, p)
CASES = [case("w4.3", w_arm=4.3), case("w4.6", w_arm=4.6),
         case("w4.0_cross5", L_cross=5), case("w4.0_cross6.5", L_cross=6.5),
         case("w4.0_lr70", L_return=70), case("w4.0_lr71", L_return=71), case("w4.0_lr73", L_return=73),
         case("w4.0_gap0.7", gap_cpw=0.7), case("w4.0_gap1.1", gap_cpw=1.1),
         case("w4.0_arm30", L_arm=30), case("w4.0_arm38", L_arm=38)]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep9"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
