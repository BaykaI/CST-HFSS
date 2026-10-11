src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\fr4e")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# 2.49/2.50 при Wb_t=24, w_a=10. Оба удачных хода - расширение, иду дальше.
B = dict(H_t=54.0, H_a=26.0, Wb_t=24.0, w_a=10.0, t_sub=0.8)
CASES = []
for wb in (24, 28, 32):
    for wa in (10, 13, 16):
        d = dict(B); d["Wb_t"] = float(wb); d["w_a"] = float(wa)
        CASES.append(("V_b%d_a%d" % (wb, wa), d))
for ht in (50, 58):
    d = dict(B); d["H_t"] = float(ht)
    CASES.append(("V_ht%d" % ht, d))
for ha in (22, 30):
    d = dict(B); d["H_a"] = float(ha)
    CASES.append(("V_ha%d" % ha, d))
for la in (24, 36):
    d = dict(B); d["L_a"] = float(la)
    CASES.append(("V_la%d" % la, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fr4e.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\fr4e.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("V_'))
