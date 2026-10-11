# -*- coding: utf-8 -*-
t = open(r"C:\WORK\antenna_check\cfsh_s.py", encoding="utf-8").read()
t = t.replace(r"cst_run\cfsh_s", r"cst_run\cf7").replace('"c8%d.cst" % wid', '"c9%d.cst" % wid')
start = t.index("# Связанное питание + закоротка на диск"); end = t.index("for f in ci.running_design_environments():")
new = '''# При зазоре 1,5 закоротка - мёртвое КЗ. Поднимаю зазор до 4-6 мм, чтобы
# закоротка стала индуктивностью (режим coupled-fed shorted monopole).
# Контроль без закоротки: w_s = 0.05 (практически нет) - нет, лучше x_s за
# пределами основания не выйдет; контроль делаю отдельной точкой w_s=0.3 узкая.
B = dict(FULL); B.update(bev=8.0, w_f=6.0, L_f=33.0, g_f=0.5)
CASES = []
for hg in (4.0, 6.0):
    for ws in (1.0, 2.0):
        d = dict(B); d["h_gap"] = hg; d["w_s"] = ws; d["x_s"] = 6.5
        CASES.append(("P_hg%.0f_w%.0f" % (hg, ws), d))
    d = dict(B); d["h_gap"] = hg; d["w_s"] = 2.0; d["x_s"] = 6.5; d["L_f"] = 28.0
    CASES.append(("P_hg%.0f_w2_lf28" % hg, d))
    d = dict(B); d["h_gap"] = hg; d["w_s"] = 2.0; d["x_s"] = 6.5; d["L_f"] = 38.0
    CASES.append(("P_hg%.0f_w2_lf38" % hg, d))

'''
t = t[:start] + new + t[end:]
open(r"C:\WORK\antenna_check\cf7.py", "w", encoding="utf-8").write(t)
import ast; ast.parse(t); print("cf7.py ok, 8 вариантов")
