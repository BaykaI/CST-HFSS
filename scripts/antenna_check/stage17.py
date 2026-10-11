# -*- coding: utf-8 -*-
"""Screening over the parameters never swept on the enlarged board."""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import parrun
CASES = [
    ("S_ref", {}),
    ("S_aarm25", dict(alpha_arm=25)), ("S_aarm30", dict(alpha_arm=30)),
    ("S_aarm40", dict(alpha_arm=40)), ("S_aarm45", dict(alpha_arm=45)),
    ("S_fg03", dict(feed_gap=0.3)), ("S_fg08", dict(feed_gap=0.8)), ("S_fg12", dict(feed_gap=1.2)),
    ("S_bow6", dict(bow=6)), ("S_bow20", dict(bow=20)),
    ("S_h88", dict(H_total=88)), ("S_h105", dict(H_total=105)),
    ("S_wg3", dict(w_gnd=3.0)), ("S_wg4", dict(w_gnd=4.0)), ("S_wg6", dict(w_gnd=6.0)),
    ("S_cross6", dict(L_cross=6)), ("S_cross10", dict(L_cross=10)),
]
parrun.run_parallel(CASES, Path(r"C:\WORK\antenna_check\cst_run\sweep17"), nworkers=4)
