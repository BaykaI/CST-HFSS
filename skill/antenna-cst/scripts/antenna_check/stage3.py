# -*- coding: utf-8 -*-
"""Extreme feasible return-arm cases: does the upper resonance reach 1990 MHz?"""
import sys
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import sweep2
CASES = [
    ("ret60_a40_gh10", dict(L_return=60,   alpha_return=40, L_ground_h=10)),
    ("ret65_a44_gh6",  dict(L_return=65.5, alpha_return=44, L_ground_h=6)),
    ("base_reset",     {}),
]
OUT = Path(r"C:\WORK\antenna_check\cst_run\sweep3"); OUT.mkdir(parents=True, exist_ok=True)
sweep2.OUT = OUT
sweep2.run_series(CASES, OUT)
