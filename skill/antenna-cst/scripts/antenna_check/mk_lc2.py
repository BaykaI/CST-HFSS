src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\flatfr4.cst", r"cst_run\lc.cst")
s = s.replace(r"cst_run\fr4sweep", r"cst_run\lc2")
s = s.replace("FULL = dict(Wb_t=24.0, Wt_t=48.0, H_t=48.0, w_a=8.0, H_a=40.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0, t_sub=1.6)",
              "FULL = dict(Wb_t=38.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=26.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0, t_sub=0.8,\n"
              "            f_l=5.0, m_a=4.0, m_p=1.4)")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Контур работает: резонанс 1778 на -28 дБ, низ 1.96. Проверяю развязку и
# двигаю верхний резонанс к центру 1850, нижний к 890.
B = dict(Wb_t=38.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, f_l=5.0, m_a=4.0, m_p=1.4)
CASES = [("E_ref", dict(B))]
for ht in (80, 85, 95):
    d = dict(B); d["H_t"] = float(ht); CASES.append(("E_trap%d" % ht, d))
for ha in (18, 22, 32):
    d = dict(B); d["H_a"] = float(ha); CASES.append(("E_arm%d" % ha, d))
for fl in (3.5, 6.5):
    d = dict(B); d["f_l"] = fl; CASES.append(("E_cap%.1f" % fl, d))
for ma in (2.5, 6.0):
    d = dict(B); d["m_a"] = ma; CASES.append(("E_ind%.1f" % ma, d))
for la in (20, 40):
    d = dict(B); d["L_a"] = float(la); CASES.append(("E_la%d" % la, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\lc2.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\lc2.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("E_'))
