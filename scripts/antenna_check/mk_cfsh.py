# -*- coding: utf-8 -*-
# 1) модель: cf.py + закорачивающая полоска от основания трапеции к диску
s = open(r"C:\WORK\antenna_check\cf.py", encoding="utf-8").read()
s = s.replace(r"cst_run\cf.cst", r"cst_run\cfsh.cst").replace("cfchk.txt", "cfshchk.txt").replace("cf_S11.txt", "cfsh_S11.txt")
s = s.replace('  StoreParameter "g_f", "0.8"     \' зазор связи',
              '  StoreParameter "g_f", "0.8"     \' зазор связи\n'
              '  StoreParameter "x_s", "6.5"     \' положение закоротки от оси\n'
              '  StoreParameter "w_s", "1.5"     \' ширина закоротки')
a = 'H("feed strip", br("Feed", "-w_f/2", "w_f/2", "h_gap", "h_gap+L_f"))'
assert a in s
s = s.replace(a, 'H("short strip", br("Short", "x_s-w_s/2", "x_s+w_s/2", "0", "h_gap"))\n'
                 'H("unite short", \'Solid.Add "L:Rad", "L:Short"\')\n' + a)
open(r"C:\WORK\antenna_check\cfsh.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s)
# 2) серия
t = open(r"C:\WORK\antenna_check\cf6.py", encoding="utf-8").read()
t = t.replace(r"cst_run\cf.cst", r"cst_run\cfsh.cst").replace(r"cst_run\cf6", r"cst_run\cfsh_s").replace('"c7%d.cst" % wid', '"c8%d.cst" % wid')
t = t.replace("w_f=2.0, L_f=15.0, g_f=0.8)", "w_f=2.0, L_f=15.0, g_f=0.8, x_s=6.5, w_s=1.5)")
assert "x_s=6.5" in t
start = t.index("# Геометрия трапеции после появления паза"); end = t.index("for f in ci.running_design_environments():")
new = '''# Связанное питание + закоротка на диск (coupled-fed shorted monopole, Wong):
# параллельная индуктивность к ёмкости связи - второй элемент согласования.
B = dict(FULL); B.update(bev=8.0, w_f=6.0, L_f=33.0, g_f=0.5)
CASES = []
for xs in (5.0, 6.5, 8.0):
    for ws in (1.0, 2.0):
        d = dict(B); d["x_s"] = xs; d["w_s"] = ws; CASES.append(("S_x%.1f_w%.0f" % (xs, ws), d))
d = dict(B); d["x_s"] = 6.5; d["w_s"] = 3.0; CASES.append(("S_x6.5_w3", d))
d = dict(B); d["x_s"] = 6.5; d["w_s"] = 1.5; d["bev"] = 6.0; CASES.append(("S_x6.5_w1.5_bv6", d))

'''
t = t[:start] + new + t[end:]
open(r"C:\WORK\antenna_check\cfsh_s.py", "w", encoding="utf-8").write(t)
ast.parse(t); print("cfsh.py + cfsh_s.py ok, 8 вариантов")
