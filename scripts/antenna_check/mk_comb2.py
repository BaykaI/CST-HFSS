src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\fin")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Z_k155 дал низ 1.99 (полоса 638-965 перекрыта целиком), верх 3.29.
# Верхом управляет высота трапеции (Z_ht80 дал 1788-2364). Подтягиваю верх,
# сохраняя масштаб 1.55, который решил низ.
B = dict(Wb_t=37.2, Wt_t=74.4, H_t=83.7, w_a=10.0, H_a=26.0, L_a=30.0, t_sub=0.8)
CASES = [("K_ref", dict(B))]
for ht in (72, 78, 90, 96, 104):
    d = dict(B); d["H_t"] = float(ht)
    CASES.append(("K_ht%d" % ht, d))
for wt in (62, 68, 82):
    d = dict(B); d["Wt_t"] = float(wt)
    CASES.append(("K_wt%d" % wt, d))
for wb in (28, 32, 44):
    d = dict(B); d["Wb_t"] = float(wb)
    CASES.append(("K_wb%d" % wb, d))
for ha in (20, 32):
    d = dict(B); d["H_a"] = float(ha)
    CASES.append(("K_ha%d" % ha, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fin.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\fin.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("K_'))
