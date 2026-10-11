# -*- coding: utf-8 -*-
"""Parasitic arm, take 2: it must DIVERGE from the driven arm.

Take 1 ran it at the same 35 degrees, giving a constant 0.8 mm gap over 48 mm -
a coupled-line short to ground, VSWR 30-60. Now the angle differs and the start
point is offset outward; every case is pre-checked for minimum clearance.
"""
import sys, math
sys.path.insert(0, r"C:\WORK\antenna_check")
from pathlib import Path
import parrun, sweep2

def min_gap(p):
    """Smallest edge-to-edge distance between driven arm and parasitic strip."""
    x_gnd = p["w_feed"]/2 + p["gap_cpw"] + p["w_gnd"]/2
    z_split = p["feed_gap"] + p["L_feed"]
    z_sh = p["L_return"]*math.cos(math.radians(p["alpha_return"]))
    x_p0 = x_gnd + p["L_ground_h"] + p["x_par_off"]
    ta = math.tan(math.radians(p["alpha_arm"])); tp = math.tan(math.radians(p["alpha_par"]))
    g = 1e9
    for i in range(101):
        z = z_split + (p["L_arm"]*math.cos(math.radians(p["alpha_arm"])))*i/100.0
        xs = p["L_cross"] + (z - z_split)*ta
        xp = x_p0 + (z - z_sh)*tp
        g = min(g, abs(xp - xs) - p["w_arm"]/2 - p["w_par"]/2)
    return g

CASES = []
for ap in (50, 55, 60, 65):
    for off in (0.0, 4.0):
        CASES.append(("Q_a%d_o%.0f" % (ap, off), dict(alpha_par=float(ap), x_par_off=off)))
CASES.append(("Q_none", dict(L_par=0.5, x_par_off=0.0)))

parrun.FULL["L_feed"] = 55.9
parrun.FULL["w_arm"] = 4.4
parrun.FULL["x_par_off"] = 0.0
good = []
for n, over in CASES:
    p = parrun.derive({**parrun.FULL, **over})
    g = min_gap(p)
    print("%-12s угол %2.0f смещение %.0f -> минимальный зазор %.2f мм %s"
          % (n, p["alpha_par"], p["x_par_off"], g, "OK" if g >= 2.5 or over.get("L_par") else "ОТКЛОНЁН"))
    if g >= 2.5 or over.get("L_par"): good.append((n, over))
print()
parrun.run_parallel(good, Path(r"C:\WORK\antenna_check\cst_run\sweep22"), nworkers=4)
