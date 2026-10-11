src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\fr4b")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Согласованный участок стоит на 2160-2530, ВЫШЕ полосы: трапецию надо растить.
# Плюс два удачных хода прошлой серии: основание 18 мм и подложка 0.8 мм.
CASES = []
for ht in (50, 54, 58, 62):
    CASES.append(("S_h%d" % ht, dict(H_t=float(ht), Wb_t=18.0, t_sub=0.8)))
for wt in (52, 58, 64):
    CASES.append(("S_w%d" % wt, dict(H_t=54.0, Wt_t=float(wt), Wb_t=18.0, t_sub=0.8)))
for v in (14, 22):
    CASES.append(("S_h54_wb%d" % v, dict(H_t=54.0, Wb_t=float(v), t_sub=0.8)))
for v in (34, 36, 44):
    CASES.append(("S_h54_ha%d" % v, dict(H_t=54.0, Wb_t=18.0, t_sub=0.8, H_a=float(v))))
CASES.append(("S_h54_t16", dict(H_t=54.0, Wb_t=18.0, t_sub=1.6)))
CASES.append(("S_h58_w58", dict(H_t=58.0, Wt_t=58.0, Wb_t=18.0, t_sub=0.8)))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fr4b.py", "w", encoding="utf-8").write(s)
import ast
ast.parse(open(r"C:\WORK\antenna_check\fr4b.py", encoding="utf-8").read())
print("синтаксис проверен, вариантов:", s.count('("S_'))
