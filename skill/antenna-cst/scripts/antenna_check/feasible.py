# -*- coding: utf-8 -*-
import math
W_sub, W_top, bow, H_sub = 110.0, 66.0, 13.0, 78.4
w_feed, gap_cpw, w_gnd, feed_gap, L_cross = 1.6, 0.6, 2.0, 0.5, 8.0
x_gnd = w_feed/2 + gap_cpw + w_gnd/2
def halfwidth(z):
    t = max(0.0, min(1.0, z/H_sub))
    return (1-t)*W_sub/2 + t*W_top/2 + 4*bow*t*(1-t)
def check_arm(L_feed, L_arm, a, w_arm=1.25):
    z_split = feed_gap + L_feed
    z_tip = z_split + L_arm*math.cos(math.radians(a))
    x_tip = L_cross + L_arm*math.sin(math.radians(a))
    ok = z_tip <= H_sub and abs(x_tip) <= halfwidth(z_tip)
    return ok, z_tip, x_tip, halfwidth(min(z_tip, H_sub))
print("ARM  L_feed=49")
print(" L_arm alpha   z_tip  x_tip  halfw  ok   path=L_feed+8+L_arm")
for L in (34, 40, 46, 52, 58):
    for a in (35, 45, 55, 65, 75):
        ok, z, x, hw = check_arm(49, L, a)
        print("  %4d %5d  %6.1f %6.1f %6.1f  %s   %.0f" % (L, a, z, x, hw, "OK " if ok else "BAD", 49+8+L))
print()
print("ARM  L_feed=36 (feed shortened to free vertical room)")
for L in (40, 46, 52, 58, 64):
    for a in (35, 45, 55, 65):
        ok, z, x, hw = check_arm(36, L, a)
        print("  %4d %5d  %6.1f %6.1f %6.1f  %s   %.0f" % (L, a, z, x, hw, "OK " if ok else "BAD", 36+8+L))
