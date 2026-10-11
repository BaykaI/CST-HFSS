src = open(r"C:\WORK\antenna_check\lc2.py", encoding="utf-8").read()
s = src.replace(r"cst_run\lc.cst", r"cst_run\lcb.cst").replace(r"cst_run\lc2", r"cst_run\bev")
s = s.replace("            f_l=5.0, m_a=4.0, m_p=1.4)", "            f_l=5.0, m_a=4.0, m_p=1.4, bev=8.0)")
start = s.index('# Контур работает'); end = s.index('for f in ci.running_design_environments():')
new = '''# Скос нижних углов трапеции - стандартный приём расширения полосы у
# пластинчатых монополей. На этой конструкции не применялся.
B = dict(Wb_t=32.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, f_l=5.0, m_a=4.0, m_p=1.4)
CASES = []
for bv in (0.5, 4, 8, 12, 15):
    d = dict(B); d["bev"] = float(bv); CASES.append(("V_b%d" % (bv*10), d))
for bv in (6, 10):
    for wb in (36, 40):
        d = dict(B); d["bev"] = float(bv); d["Wb_t"] = float(wb)
        CASES.append(("V_b%d_w%d" % (bv, wb), d))
for bv in (6, 10):
    d = dict(B); d["bev"] = float(bv); d["H_t"] = 84.0
    CASES.append(("V_b%d_h84" % bv, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\bev.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\bev.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("V_'))
