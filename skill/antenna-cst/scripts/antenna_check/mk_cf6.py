# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\cf5.py", encoding="utf-8").read()
s = s.replace(r"cst_run\cf5", r"cst_run\cf6").replace('"c6%d.cst" % wid', '"c7%d.cst" % wid')
start = s.index("# Цель 1,6-1,7."); end = s.index("for f in ci.running_design_environments():")
new = '''# Геометрия трапеции после появления паза: основание (паз съел 7 мм из 34),
# верх, высота. База 6x33x0,5, скос 8 -> 1,74/1,84.
B = dict(FULL); B.update(bev=8.0, w_f=6.0, L_f=33.0, g_f=0.5)
CASES = []
for wb in (30.0, 38.0, 42.0):
    d = dict(B); d["Wb_t"] = wb; CASES.append(("G_wb%.0f" % wb, d))
for wt in (54.0, 62.0):
    d = dict(B); d["Wt_t"] = wt; CASES.append(("G_wt%.0f" % wt, d))
for ht in (76.0, 84.0):
    d = dict(B); d["H_t"] = ht; CASES.append(("G_ht%.0f" % ht, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\cf6.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("cf6.py ok, 7 вариантов")
