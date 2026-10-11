src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\fr4d")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# 2.53/2.48 при H_a=26, Wb_t=22. Wb_t=22 - точка равновесия полос.
# Мелкий шаг вокруг неё + ширина плеча и зазор, не перебранные на текстолите.
B = dict(H_t=54.0, H_a=26.0, Wb_t=22.0, t_sub=0.8)
CASES = []
for wb in (20, 22, 24):
    for wa in (6, 8, 10):
        d = dict(B); d["Wb_t"] = float(wb); d["w_a"] = float(wa)
        CASES.append(("U_b%d_a%d" % (wb, wa), d))
for g in (2.0, 2.5):
    d = dict(B); d["h_gap"] = g
    CASES.append(("U_g%.1f" % g, d))
for wt in (44, 52):
    d = dict(B); d["Wt_t"] = float(wt)
    CASES.append(("U_wt%d" % wt, d))
for ha in (24, 28):
    d = dict(B); d["H_a"] = float(ha)
    CASES.append(("U_ha%d" % ha, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fr4d.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\fr4d.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("U_'))
