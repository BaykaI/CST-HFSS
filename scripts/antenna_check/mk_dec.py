src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4.cst", r"cst_run\flatrap.cst")
s = s.replace(r"cst_run\flatfr4.cst", r"cst_run\flatrap.cst")
s = s.replace(r"cst_run\fr4sweep", r"cst_run\dec")
s = s.replace("FULL = dict(Wb_t=24.0, Wt_t=48.0, H_t=48.0, w_a=8.0, H_a=40.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0, t_sub=1.6)",
              "FULL = dict(Wb_t=38.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=26.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0, t_sub=0.8,\n"
              "            w_m=1.0, a_m=6.0, p_m=2.2)")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# ПРОВЕРКА РАЗВЯЗКИ. Меняю только плечи, потом только трапецию.
# Если секции независимы, каждый параметр двинет СВОЙ резонанс и не тронет чужой.
B = dict(Wb_t=38.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, w_m=1.0, a_m=6.0, p_m=2.2)
CASES = [("D_ref", dict(B))]
for ha in (14, 20, 34):
    d = dict(B); d["H_a"] = float(ha); CASES.append(("D_arm%d" % ha, d))
for ht in (70, 80, 100):
    d = dict(B); d["H_t"] = float(ht); CASES.append(("D_trap%d" % ht, d))
for am in (3.0, 9.0):
    d = dict(B); d["a_m"] = am; CASES.append(("D_mea%.0f" % am, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\dec.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\dec.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("D_'))
