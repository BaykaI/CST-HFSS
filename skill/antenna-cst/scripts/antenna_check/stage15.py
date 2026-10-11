# -*- coding: utf-8 -*-
"""Bring the CPW feed to 50 ohm. Current leader runs a ~74 ohm line - a systematic
error sitting underneath every result so far. Several (w_feed, gap) pairs give 50 ohm;
they are not equivalent, because both also shift x_gnd and thus the whole return arm."""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
def case(name, **kw):
    p = dict(W_sub=120, W_top=95, H_total=95, L_return=71, alpha_return=42,
             L_ground_h=7, gap_cpw=0.9, L_arm=34, alpha_arm=35, w_arm=4.2,
             w_feed=1.6, w_gnd=2.0)
    p.update(kw)
    z = p["L_return"]*math.cos(math.radians(p["alpha_return"]))
    p["L_feed"] = round(max(49.0, z + 3.0), 1)
    return (name, p)
CASES = [
    ("Z_ref74",      case("x", )[1]),                                  # 74 ohm reference
    ("Z50_wf16",     case("x", w_feed=1.6, gap_cpw=0.20)[1]),          # 50 ohm, narrow gap
    ("Z50_wf22",     case("x", w_feed=2.2, gap_cpw=0.29)[1]),          # 50 ohm
    ("Z50_wf30",     case("x", w_feed=3.0, gap_cpw=0.43)[1]),          # 50 ohm
    ("Z50_wf40",     case("x", w_feed=4.0, gap_cpw=0.67)[1]),          # 50 ohm, wide strip
    ("Z58_wf16",     case("x", w_feed=1.6, gap_cpw=0.35)[1]),          # 58 ohm, halfway
    ("Z66_wf16",     case("x", w_feed=1.6, gap_cpw=0.60)[1]),          # 66 ohm, original
    ("Z50_wf30_wg4", case("x", w_feed=3.0, gap_cpw=0.43, w_gnd=4.0)[1]),
    ("Z50_wf16_wg4", case("x", w_feed=1.6, gap_cpw=0.20, w_gnd=4.0)[1]),
    ("Zlow_wf40g04", case("x", w_feed=4.0, gap_cpw=0.40)[1]),          # ~40 ohm, deliberately below
]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep15"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
