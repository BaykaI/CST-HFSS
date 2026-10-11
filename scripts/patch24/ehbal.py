# -*- coding: utf-8 -*-
"""Баланс E/H для КП: |Eth|/|Eph| (дБ) и arg(Eth)-arg(Eph) на theta 30/45/60 в сечениях phi 0/45/90/135.
  ehbal.py tag [tag ...] [f=2.45]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\thick_fr4")
import patchlib as pl

tags = [a for a in sys.argv[1:] if "=" not in a]
F = float(dict(a.split("=") for a in sys.argv[1:] if "=" in a).get("f", 2.45))
for tag in tags:
    d = np.load(pl.ROOT / "runs" / tag / "data.npz")
    th, ph, ng = d["theta"], d["phi"], int(d["ng"])
    i = int(np.argmin(np.abs(d["ff_freqs"].astype(float) - F)))
    Et, Ep = d["Et"][i], d["Ep"][i]
    out = []
    for p0 in (0, 45, 90, 135):
        cell = []
        for t0 in (30, 45, 60):
            k = [j for j in range(ng) if th[j] == t0 and ph[j] == p0][0]
            ratio = 20 * np.log10(abs(Et[k]) / abs(Ep[k]))
            dphi = np.degrees(np.angle(Et[k] / Ep[k]))
            cell.append("%+5.1f/%+4.0f" % (ratio, dphi))
        out.append("phi%3d: %s" % (p0, " ".join(cell)))
    print("%-12s f=%.3f  (th30 th45 th60: дБ |Eth/Eph| / град)" % (tag, F))
    for s in out:
        print("   ", s)
