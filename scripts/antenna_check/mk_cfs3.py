# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\cfs2.py", encoding="utf-8").read()
s = s.replace(r"cst_run\cfs2", r"cst_run\cfs3").replace('"c3%d.cst" % wid', '"c4%d.cst" % wid')
start = s.index("# Ход по ёмкости связи"); end = s.index("for f in ci.running_design_environments():")
new = '''# Уточнение вокруг лучшего: w_f 4, L_f 30, g_f 0,5 -> 1,88/1,95.
B = dict(FULL); B["bev"] = 8.0; B["g_f"] = 0.5
CASES = []
for wf in (6.0, 8.0):
    d = dict(B); d["w_f"] = wf; d["L_f"] = 30.0; CASES.append(("C3_w%.0f_lf30" % wf, d))
for lf in (27.0, 33.0):
    d = dict(B); d["w_f"] = 4.0; d["L_f"] = lf; CASES.append(("C3_w4_lf%.0f" % lf, d))
d = dict(B); d["w_f"] = 6.0; d["L_f"] = 27.0; CASES.append(("C3_w6_lf27", d))
d = dict(B); d["w_f"] = 4.0; d["L_f"] = 30.0; d["g_f"] = 0.7; CASES.append(("C3_w4_lf30_g0.7", d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\cfs3.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("cfs3.py ok, 6 вариантов")
