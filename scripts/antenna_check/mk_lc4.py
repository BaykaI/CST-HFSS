src = open(r"C:\WORK\antenna_check\lc2.py", encoding="utf-8").read()
s = src.replace(r"cst_run\lc2", r"cst_run\lc4")
start = s.index('# Контур работает'); end = s.index('for f in ci.running_design_environments():')
new = '''# F_wb32 дал 2.04/2.11 - лучшее за работу. Довожу вокруг: основание 28-36,
# высота трапеции 78-82, плюс ширина верха и длина пальцев.
B = dict(Wb_t=32.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, f_l=5.0, m_a=4.0, m_p=1.4)
CASES = [("G_ref", dict(B))]
for wb in (28, 30, 34, 36):
    d = dict(B); d["Wb_t"] = float(wb); CASES.append(("G_b%d" % wb, d))
for ht in (78, 82, 84):
    d = dict(B); d["H_t"] = float(ht); CASES.append(("G_h%d" % ht, d))
for wt in (54, 62):
    d = dict(B); d["Wt_t"] = float(wt); CASES.append(("G_wt%d" % wt, d))
for ha in (22, 30):
    d = dict(B); d["H_a"] = float(ha); CASES.append(("G_a%d" % ha, d))
for fl in (4.6, 5.4):
    d = dict(B); d["f_l"] = fl; CASES.append(("G_fl%.1f" % fl, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\lc4.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\lc4.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("G_'))
