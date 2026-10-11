src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\fin3")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# 2.03/2.44 при H_t=90, Wt_t=58, Wb_t=44. Верх улучшается с ростом высоты
# трапеции (76 -> 4.4, 90 -> 2.44). Иду дальше вверх, низ уже с запасом.
B = dict(Wb_t=44.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=26.0, L_a=30.0, t_sub=0.8)
CASES = []
for ht in (88, 94, 100, 106):
    for wt in (54, 58, 62):
        d = dict(B); d["H_t"] = float(ht); d["Wt_t"] = float(wt)
        CASES.append(("M_h%d_w%d" % (ht, wt), d))
for ha in (20, 32):
    d = dict(B); d["H_a"] = float(ha)
    CASES.append(("M_ha%d" % ha, d))
for wb in (38, 50):
    d = dict(B); d["Wb_t"] = float(wb)
    CASES.append(("M_wb%d" % wb, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fin3.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\fin3.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("M_'))
