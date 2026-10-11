src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\up")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Минимум нижней полосы стоит на ~730 МГц, ниже диапазона: участок 614-890
# заходит в 824-960 только краем. Поднимаю резонанс к 890, укорачивая плечи
# (путь 146 мм -> ~120). Запас на 824 избыточен, на 960 в обрез.
B = dict(Wb_t=38.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=26.0, L_a=30.0, t_sub=0.8)
CASES = [("A_ref", dict(B))]
for ha in (12, 16, 20):
    for la in (12, 20, 30):
        d = dict(B); d["H_a"] = float(ha); d["L_a"] = float(la)
        CASES.append(("A_h%d_l%d" % (ha, la), d))
for la in (14, 22):
    d = dict(B); d["L_a"] = float(la)
    CASES.append(("A_la%d" % la, d))
for ht in (84, 96):
    d = dict(B); d["H_t"] = float(ht); d["H_a"] = 16.0; d["L_a"] = 20.0
    CASES.append(("A_ht%d" % ht, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\up.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\up.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("A_'))
