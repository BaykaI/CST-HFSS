src = open(r"C:\WORK\antenna_check\lc2.py", encoding="utf-8").read()
s = src.replace(r"cst_run\lc.cst", r"cst_run\lcf.cst")
s = s.replace(r"cst_run\lc2", r"cst_run\sh")
s = s.replace("            f_l=5.0, m_a=4.0, m_p=1.4)",
              "            f_l=5.0, m_a=4.0, m_p=1.4, x_sh=8.0, w_sh=2.0)")
start = s.index('# Контур работает'); end = s.index('for f in ci.running_design_environments():')
new = '''# Перемычка на 8 мм закоротила трапецию (КСВН 45). R на 893 МГц равен 86 Ом,
# перемычка должна его снизить - но расстояние критично. Перебираю.
B = dict(Wb_t=32.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, f_l=5.0, m_a=4.0, m_p=1.4, w_sh=2.0)
CASES = []
for xs in (3, 5, 11, 13, 15):
    d = dict(B); d["x_sh"] = float(xs); CASES.append(("S_x%d" % xs, d))
for ws in (0.8, 4.0):
    d = dict(B); d["x_sh"] = 13.0; d["w_sh"] = ws; CASES.append(("S_w%.1f" % ws, d))
for xs in (5, 13):
    d = dict(B); d["x_sh"] = float(xs); d["Wb_t"] = 24.0
    CASES.append(("S_x%d_b24" % xs, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\sh.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\sh.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("S_'))
