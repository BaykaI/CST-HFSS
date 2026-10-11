# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\cfs4.py", encoding="utf-8").read()
s = s.replace(r"cst_run\cfs4", r"cst_run\cf5").replace('"c5%d.cst" % wid', '"c6%d.cst" % wid')
start = s.index("# Финальные точки по трендам"); end = s.index("for f in ci.running_design_environments():")
new = '''# Цель 1,6-1,7. База 6x33x0,5 при скосе 8 даёт 1,74/1,84. Перенастраиваю
# рычаги, чьи оптимумы находились при прямом питании: h_gap, bev, H_a.
B = dict(FULL); B.update(bev=8.0, w_f=6.0, L_f=33.0, g_f=0.5)
CASES = []
for hg in (1.0, 2.0, 2.5):
    d = dict(B); d["h_gap"] = hg; CASES.append(("R_hg%.1f" % hg, d))
for bv in (6.0, 7.0):
    d = dict(B); d["bev"] = bv; CASES.append(("R_bv%.0f" % bv, d))
for ha in (30.0, 34.0):
    d = dict(B); d["H_a"] = ha; CASES.append(("R_ha%.0f" % ha, d))
d = dict(B); d["bev"] = 6.0; d["H_a"] = 30.0; CASES.append(("R_bv6_ha30", d))
d = dict(B); d["h_gap"] = 2.0; d["H_a"] = 30.0; CASES.append(("R_hg2_ha30", d))
d = dict(B); d["bev"] = 6.0; d["h_gap"] = 2.0; CASES.append(("R_bv6_hg2", d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\cf5.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("cf5.py ok, 10 вариантов")
