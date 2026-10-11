# -*- coding: utf-8 -*-
"""Where exactly does the parasitic strip sit relative to the signal arm?"""
import math
# leader configuration
w_feed, gap_cpw, w_gnd, L_ground_h = 1.6, 0.9, 2.0, 7.0
L_return, alpha_return = 71.0, 42.0
L_feed, feed_gap, L_cross, L_arm, alpha_arm, w_arm = 55.9, 0.5, 8.0, 34.0, 35.0, 4.4
L_par, alpha_par, w_par = 48.0, 35.0, 2.5
x_gnd = w_feed/2 + gap_cpw + w_gnd/2
z_split = feed_gap + L_feed
z_sh = L_return*math.cos(math.radians(alpha_return))
x_par0 = x_gnd + L_ground_h
print("СИГНАЛЬНАЯ ДОРОЖКА")
print("  вертикальный участок: x = 0 +- %.2f, z от 2.1 до %.1f" % (w_arm/2, z_split))
print("  поперечина до x = %.1f на z = %.1f" % (L_cross, z_split))
x_tip = L_cross + L_arm*math.sin(math.radians(alpha_arm))
z_tip = z_split + L_arm*math.cos(math.radians(alpha_arm))
print("  рука до (%.1f, %.1f)" % (x_tip, z_tip))
print("\nПАССИВНОЕ ПЛЕЧО")
print("  старт (%.1f, %.1f), край земли x_gnd=%.2f" % (x_par0, z_sh, x_gnd))
x_ptip = x_par0 + L_par*math.sin(math.radians(alpha_par))
z_ptip = z_sh + L_par*math.cos(math.radians(alpha_par))
print("  конец (%.1f, %.1f)" % (x_ptip, z_ptip))
print("\nЗАЗОР МЕЖДУ НИМИ по высоте:")
for z in (57, 62, 67, 72, 77, 82):
    xs = L_cross + (z - z_split)*math.tan(math.radians(alpha_arm)) if z >= z_split else None
    xp = x_par0 + (z - z_sh)*math.tan(math.radians(alpha_par))
    if xs is not None:
        gap = abs(xp - xs) - w_arm/2 - w_par/2
        print("  z=%2d: сигнал x=%5.1f, пассив x=%5.1f -> зазор %.2f мм%s"
              % (z, xs, xp, gap, "   <-- КАСАНИЕ" if gap <= 0 else ""))
