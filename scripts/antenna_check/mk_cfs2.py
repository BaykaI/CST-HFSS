# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\cfs.py", encoding="utf-8").read()
s = s.replace(r"cst_run\cfs", r"cst_run\cfs2").replace('"c2%d.cst" % wid', '"c3%d.cst" % wid')
start = s.index("# Связанное (ёмкостное) питание"); end = s.index("for f in ci.running_design_environments():")
new = '''# Ход по ёмкости связи монотонный: L_f 10/15/20 -> КСВН 15/6,9/3,8. Ёмкости
# мало. Продолжаю: перекрытие 30 и 40, зазор 0,3 (предел фрезы) и 0,5.
B = dict(FULL); B["bev"] = 8.0
CASES = []
for lf in (30.0, 40.0):
    for gf in (0.3, 0.5):
        d = dict(B); d["L_f"] = lf; d["g_f"] = gf
        CASES.append(("C2_lf%.0f_g%.1f" % (lf, gf), d))
d = dict(B); d["L_f"] = 30.0; d["g_f"] = 0.5; d["w_f"] = 4.0; CASES.append(("C2_lf30_g0.5_w4", d))
d = dict(B); d["L_f"] = 40.0; d["g_f"] = 0.3; d["w_f"] = 1.0; CASES.append(("C2_lf40_g0.3_w1", d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\cfs2.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("cfs2.py ok, 6 вариантов")
