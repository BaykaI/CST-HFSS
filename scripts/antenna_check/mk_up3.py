src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\up3")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Развязка найдена: ШИРИНЫ трапеции двигают верх, почти не трогая низ
# (Wb_t=32 дал верх 1.78). Беру конфигурацию с минимумом низа В ПОЛОСЕ
# (короткие плечи, H_t=90, участок 710-986) и чиню верх ширинами.
B = dict(Wb_t=38.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=12.0, L_a=12.0, t_sub=0.8)
CASES = [("C_ref", dict(B))]
for wb in (26, 30, 34, 42):
    d = dict(B); d["Wb_t"] = float(wb)
    CASES.append(("C_wb%d" % wb, d))
for wt in (50, 54, 64, 70):
    d = dict(B); d["Wt_t"] = float(wt)
    CASES.append(("C_wt%d" % wt, d))
for wb, wt in ((30, 64), (30, 70), (34, 64), (26, 70)):
    d = dict(B); d["Wb_t"] = float(wb); d["Wt_t"] = float(wt)
    CASES.append(("C_b%d_t%d" % (wb, wt), d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\up3.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\up3.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("C_'))
