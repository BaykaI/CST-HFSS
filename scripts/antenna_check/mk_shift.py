src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\shift")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Участок КСВН<2 стоит на 2388-2892 (центр 2640). Нужен на 1850 -> увеличить
# трапецию в ~1.43 раза. Плечи подстраиваю следом, чтобы не потерять низ.
B = dict(Wb_t=24.0, Wt_t=48.0, H_t=54.0, w_a=10.0, H_a=26.0, L_a=30.0, t_sub=0.8)
CASES = []
for k in (1.15, 1.30, 1.43, 1.55):
    d = dict(B)
    d["H_t"] = round(54*k, 1); d["Wt_t"] = round(48*k, 1); d["Wb_t"] = round(24*k, 1)
    CASES.append(("Z_k%d" % int(k*100), d))
# при увеличенной трапеции низ уедет вниз - укорачиваю плечи
for k in (1.30, 1.43):
    for ha in (14, 20):
        d = dict(B)
        d["H_t"] = round(54*k,1); d["Wt_t"] = round(48*k,1); d["Wb_t"] = round(24*k,1)
        d["H_a"] = float(ha)
        CASES.append(("Z_k%d_a%d" % (int(k*100), ha), d))
# растим только высоту трапеции, ширину оставляем
for ht in (64, 72, 80):
    d = dict(B); d["H_t"] = float(ht)
    CASES.append(("Z_ht%d" % ht, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\shift.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\shift.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("Z_'))
