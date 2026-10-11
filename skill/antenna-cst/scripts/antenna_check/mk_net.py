src = open(r"C:\WORK\antenna_check\lc2.py", encoding="utf-8").read()
s = src.replace(r"cst_run\lc.cst", r"cst_run\lcm.cst").replace(r"cst_run\lc2", r"cst_run\net")
s = s.replace("FULL = dict(Wb_t=38.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=26.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0, t_sub=0.8,\n"
              "            f_l=5.0, m_a=4.0, m_p=1.4)",
              "FULL = dict(Wb_t=34.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0, t_sub=0.8, bev=3.0,\n"
              "            f_l=5.0, m_a=4.0, m_p=1.4,\n"
              "            ln1=4.0, ln2=4.0, wn=0.3, cf_l=6.5, x_c=8.0)")
start = s.index('# Контур работает'); end = s.index('for f in ci.running_design_environments():')
new = '''# Печатная цепь работает мощно, но не на тех частотах: резонанс -38.8 дБ на
# 2086. Подстраиваю её размерами: длины линий, длина пальцев, положение.
B = dict(Wb_t=34.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, bev=3.0, f_l=5.0, m_a=4.0, m_p=1.4,
         ln1=4.0, ln2=4.0, wn=0.3, cf_l=6.5, x_c=8.0)
CASES = [("N_ref", dict(B))]
for cl in (2.0, 4.0, 9.0, 12.0):
    d = dict(B); d["cf_l"] = cl; CASES.append(("N_cl%.0f" % cl, d))
for l1 in (1.5, 2.5, 6.0):
    d = dict(B); d["ln1"] = l1; CASES.append(("N_l1_%.1f" % l1, d))
for l2 in (1.5, 2.5, 6.0):
    d = dict(B); d["ln2"] = l2; CASES.append(("N_l2_%.1f" % l2, d))
for wn in (0.6, 1.2):
    d = dict(B); d["wn"] = wn; CASES.append(("N_wn%.1f" % wn, d))
for xc in (14.0, 20.0):
    d = dict(B); d["x_c"] = xc; CASES.append(("N_xc%.0f" % xc, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\net.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\net.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("N_'))
