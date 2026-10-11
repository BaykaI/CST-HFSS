src = open(r"C:\WORK\antenna_check\lc2.py", encoding="utf-8").read()
s = src.replace(r"cst_run\lc.cst", r"cst_run\two.cst").replace(r"cst_run\lc2", r"cst_run\two2")
s = s.replace("FULL = dict(Wb_t=38.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=26.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0, t_sub=0.8,\n"
              "            f_l=5.0, m_a=4.0, m_p=1.4)",
              "FULL = dict(Wb_t=24.0, Wt_t=50.0, H_t=70.0, w_a=10.0, H_a=26.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0, t_sub=0.8,\n"
              "            l_f2=9.0, m2_a=4.0, w_b=6.0, x_b=34.0, H_b=86.0)")
start = s.index('# Контур работает'); end = s.index('for f in ci.running_design_environments():')
new = '''# ПРОВЕРКА РАЗВЯЗКИ параллельной схемы. Трапеция должна двигать ТОЛЬКО верх,
# ветвь B (линия к плечам) - ТОЛЬКО низ. Если так, полосы настраиваются отдельно.
B = dict(Wb_t=24.0, Wt_t=50.0, H_t=70.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, l_f2=9.0, m2_a=4.0, w_b=6.0, x_b=34.0, H_b=86.0)
CASES = [("T_ref", dict(B))]
for ht in (60, 80):
    d = dict(B); d["H_t"] = float(ht); CASES.append(("T_trap%d" % ht, d))
for hb in (76, 96):
    d = dict(B); d["H_b"] = float(hb); CASES.append(("T_brB%d" % hb, d))
for lf in (6.0, 12.0):
    d = dict(B); d["l_f2"] = lf; CASES.append(("T_cap%.0f" % lf, d))
for wb in (3.0, 10.0):
    d = dict(B); d["w_b"] = wb; CASES.append(("T_wb%.0f" % wb, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\two2.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\two2.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("T_'))
