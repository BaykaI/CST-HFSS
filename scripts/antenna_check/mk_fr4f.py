src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\fr4f")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Плато 2.49. H_a=30 дал низ 2.42, w_a=13 дал верх 2.42 - по отдельности.
# Проверяю, складываются ли (за сессию аддитивность не подтверждалась ни разу).
B = dict(H_t=54.0, H_a=26.0, Wb_t=24.0, w_a=10.0, t_sub=0.8)
CASES = []
for ha in (28, 30, 32):
    for wa in (13, 16):
        d = dict(B); d["H_a"] = float(ha); d["w_a"] = float(wa)
        CASES.append(("X_a%d_w%d" % (ha, wa), d))
for ht in (56, 58, 60):
    d = dict(B); d["H_t"] = float(ht); d["H_a"] = 30.0; d["w_a"] = 13.0
    CASES.append(("X_ht%d" % ht, d))
for g in (1.2, 1.8):
    d = dict(B); d["H_a"] = 30.0; d["w_a"] = 13.0; d["h_gap"] = g
    CASES.append(("X_g%.1f" % g, d))
for wt in (44, 52):
    d = dict(B); d["H_a"] = 30.0; d["w_a"] = 13.0; d["Wt_t"] = float(wt)
    CASES.append(("X_wt%d" % wt, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fr4f.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\fr4f.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("X_'))
