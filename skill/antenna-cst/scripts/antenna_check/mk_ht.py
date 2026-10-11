# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\gp.py", encoding="utf-8").read()
s = s.replace(r"cst_run\gp", r"cst_run\ht2").replace('"g8%d.cst" % wid', '"h9%d.cst" % wid')
start = s.index("# ОШИБКА В ГЕОМЕТРИИ"); end = s.index("for f in ci.running_design_environments():")
new = '''# Нижняя полоса - четвертьволновая мода самой трапеции (плечи и зазор её не
# двигают). Рычаг частоты низа - высота трапеции H_t; верх при скосе 8 имеет
# запас 470 МГц и сдвиг переживёт. Плюс пальцы контура f_l как второй рычаг.
B = dict(FULL); B["bev"] = 8.0
CASES = []
for ht in (70.0, 75.0):
    d = dict(B); d["H_t"] = ht; CASES.append(("T_ht%.0f" % ht, d))
d = dict(B); d["f_l"] = 4.5; CASES.append(("T_fl4.5", d))
for ht in (70.0, 75.0):
    d = dict(B); d["H_t"] = ht; d["f_l"] = 4.5; CASES.append(("T_ht%.0f_fl4.5" % ht, d))
d = dict(B); d["H_t"] = 72.0; d["Wb_t"] = 30.0; CASES.append(("T_ht72_wb30", d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\ht2.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("ht2.py ok, 6 вариантов")
