src = open(r"C:\WORK\antenna_check\bev.py", encoding="utf-8").read()
s = src.replace(r"cst_run\bev", r"cst_run\bev2")
start = s.index('# Скос нижних углов'); end = s.index('for f in ci.running_design_environments():')
new = '''# Скос 4 дал верх 1.96, скос 6 с основанием 40 дал низ 1.82. Компромисс между.
B = dict(Wb_t=32.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, f_l=5.0, m_a=4.0, m_p=1.4)
CASES = []
for bv in (3, 4, 5, 6):
    for wb in (34, 36, 38):
        d = dict(B); d["bev"] = float(bv); d["Wb_t"] = float(wb)
        CASES.append(("W_b%d_w%d" % (bv, wb), d))
for bv in (4, 5):
    d = dict(B); d["bev"] = float(bv); d["Wb_t"] = 36.0; d["H_a"] = 24.0
    CASES.append(("W_b%d_a24" % bv, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\bev2.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\bev2.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("W_'))
