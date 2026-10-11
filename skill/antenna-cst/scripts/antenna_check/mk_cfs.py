# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\fl.py", encoding="utf-8").read()
s = s.replace(r"cst_run\lcb.cst", r"cst_run\cf.cst").replace(r"cst_run\fl", r"cst_run\cfs").replace('"f1%d.cst" % wid', '"c2%d.cst" % wid')
s = s.replace("f_l=5.0, m_a=4.0, m_p=1.4)", "f_l=5.0, m_a=4.0, m_p=1.4,\n            w_f=2.0, L_f=15.0, g_f=0.8)")
assert "w_f=2.0" in s
start = s.index("# Частотой нижней полосы"); end = s.index("for f in ci.running_design_environments():")
new = '''# Связанное (ёмкостное) питание по Wong: полоска питания в пазу основания
# трапеции, связь через зазоры. Ёмкость зазора компенсирует индуктивную
# реактивность излучателя - ожидаю двойной резонанс и расширение низа.
B = dict(FULL); B["bev"] = 8.0
CASES = []
for lf in (10.0, 15.0, 20.0, 25.0):
    for gf in (0.5, 1.0):
        d = dict(B); d["L_f"] = lf; d["g_f"] = gf
        CASES.append(("C_lf%.0f_g%.1f" % (lf, gf), d))
d = dict(B); d["L_f"] = 15.0; d["g_f"] = 0.8; d["w_f"] = 3.0; CASES.append(("C_lf15_g0.8_w3", d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\cfs.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("cfs.py ok, 9 вариантов")
