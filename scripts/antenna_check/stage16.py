# -*- coding: utf-8 -*-
"""50-ohm feed line series, run in parallel, with reproducibility controls."""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import parrun
CASES = [
    # reproducibility controls: identical geometry, deliberately placed in different workers
    ("REF_a", {}), ("REF_b", {}), ("REF_c", {}), ("REF_d", {}),
    # impedance ladder at fixed strip width
    ("Z58_g035", dict(gap_cpw=0.35)),
    ("Z66_g060", dict(gap_cpw=0.60)),
    ("Z69_g070", dict(gap_cpw=0.70)),
    ("Z77_g110", dict(gap_cpw=1.10)),
    # 50 ohm reached four different ways
    ("Z50_wf16", dict(w_feed=1.6, gap_cpw=0.20)),
    ("Z50_wf22", dict(w_feed=2.2, gap_cpw=0.29)),
    ("Z50_wf30", dict(w_feed=3.0, gap_cpw=0.43)),
    ("Z50_wf40", dict(w_feed=4.0, gap_cpw=0.67)),
    # ground strip width - never swept before
    ("Z50_wf30_wg4", dict(w_feed=3.0, gap_cpw=0.43, w_gnd=4.0)),
    ("Z74_wg4",      dict(w_gnd=4.0)),
    ("Z74_wg6",      dict(w_gnd=6.0)),
    ("Zlow_wf40g040", dict(w_feed=4.0, gap_cpw=0.40)),
]
parrun.run_parallel(CASES, Path(r"C:\WORK\antenna_check\cst_run\sweep16"), nworkers=4)
