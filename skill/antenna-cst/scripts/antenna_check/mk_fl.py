# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\ht2.py", encoding="utf-8").read()
s = s.replace(r"cst_run\ht2", r"cst_run\fl").replace('"h9%d.cst" % wid', '"f1%d.cst" % wid')
start = s.index("# Нижняя полоса - четвертьволновая"); end = s.index("for f in ci.running_design_environments():")
new = '''# Частотой нижней полосы управляет ёмкость контура: f_l 5,0 -> 4,5 уронил низ
# с ~800 до ~640 МГц. Значит длиннее пальцы поднимут низ к 900. Заодно видно,
# линейный это ход (тогда ±0,1 мм фрезы = ±32 МГц) или скачок моды.
B = dict(FULL); B["bev"] = 8.0
CASES = []
for fl in (4.75, 5.25, 5.5, 6.0):
    d = dict(B); d["f_l"] = fl; CASES.append(("F_fl%.2f" % fl, d))
for fl in (5.5, 6.0):
    d = dict(B); d["f_l"] = fl; d["H_a"] = 34.0; CASES.append(("F_fl%.2f_ha34" % fl, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fl.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("fl.py ok, 6 вариантов")
