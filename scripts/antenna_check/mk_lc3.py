src = open(r"C:\WORK\antenna_check\lc2.py", encoding="utf-8").read()
s = src.replace(r"cst_run\lc2", r"cst_run\lc3")
start = s.index('# Контур работает'); end = s.index('for f in ci.running_design_environments():')
new = '''# E_trap80: резонансы 876 и 1877 - оба в полосах, КСВН 1.74/2.48.
# Верхней не хватает краёв (участок 1769-1970 при нужных 1710-1990). Расширяю.
B = dict(Wb_t=38.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, f_l=5.0, m_a=4.0, m_p=1.4)
CASES = [("F_ref", dict(B))]
for ht in (76, 78, 82, 84):
    d = dict(B); d["H_t"] = float(ht); CASES.append(("F_h%d" % ht, d))
for ha in (18, 22, 30):
    d = dict(B); d["H_a"] = float(ha); CASES.append(("F_a%d" % ha, d))
for wt in (52, 64):
    d = dict(B); d["Wt_t"] = float(wt); CASES.append(("F_wt%d" % wt, d))
for wb in (32, 44):
    d = dict(B); d["Wb_t"] = float(wb); CASES.append(("F_wb%d" % wb, d))
for fl in (4.2, 5.8):
    d = dict(B); d["f_l"] = fl; CASES.append(("F_fl%.1f" % fl, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\lc3.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\lc3.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("F_'))
