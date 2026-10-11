# -*- coding: utf-8 -*-
import math
BASE = dict(L_feed=49.0, L_cross=8.0, L_arm=34.0, alpha_arm=35.0, L_return=55.0,
            alpha_return=32.0, L_ground_h=22.0, w_arm=1.25, W_top=66.0, W_sub=110.0,
            bow=13.0, H_total=80.0, w_gnd=2.0, gap_cpw=0.6, w_feed=1.6, feed_gap=0.5)
def feasible(p):
    H_sub = p["H_total"] - 1.6
    def halfw(z):
        t = max(0.0, min(1.0, z/H_sub))
        return (1-t)*p["W_sub"]/2 + t*p["W_top"]/2 + 4*p["bow"]*t*(1-t)
    x_gnd = p["w_feed"]/2 + p["gap_cpw"] + p["w_gnd"]/2
    z_split = p["feed_gap"] + p["L_feed"]
    ra, rr = math.radians(p["alpha_arm"]), math.radians(p["alpha_return"])
    z_tip = z_split + p["L_arm"]*math.cos(ra); x_tip = p["L_cross"] + p["L_arm"]*math.sin(ra)
    z_sh = p["L_return"]*math.cos(rr); x_foot = x_gnd + p["L_ground_h"] + p["L_return"]*math.sin(rr)
    if p["W_top"] > p["W_sub"]: return "W_top>W_sub"
    if not 5 < p["alpha_arm"] < 85: return "alpha_arm"
    if not 5 < p["alpha_return"] < 85: return "alpha_return"
    if z_tip > H_sub: return "tip above board"
    if abs(x_tip) > halfw(z_tip): return "tip past edge"
    if z_sh > H_sub: return "shoulder above board"
    if abs(x_foot) > halfw(z_sh): return "foot past edge"
    if z_split - p["w_arm"]/2 <= z_sh + p["w_gnd"]/2: return "copper touch"
    return None
best = None
for lgh in (6, 8, 10, 12, 14, 16, 18, 22):
    for a in range(6, 85):
        for lr in [x*0.5 for x in range(80, 220)]:
            p = {**BASE, "L_return": lr, "alpha_return": a, "L_ground_h": lgh}
            if feasible(p) is None and (best is None or lr > best[0]): best = (lr, a, lgh)
print("max feasible L_return = %.1f mm  (alpha_return=%d, L_ground_h=%d)" % best)
print("baseline L_return = 55.0 mm")
s = (2532.0-2421.6)/(55.0-50.0)
print("\nmeasured: L_return 55->2421.6 MHz, 52->2472.0, 50->2532.0  =>  %.1f MHz/mm" % -s)
print("at max feasible L_return=%.1f  ->  %.0f MHz (extrapolated)" % (best[0], 2421.6 - s*(best[0]-55.0)))
print("needed to reach 1850 MHz     ->  L_return = %.1f mm" % (55.0 + (2421.6-1850)/s))
