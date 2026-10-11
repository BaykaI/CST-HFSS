src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\fr4c")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Трапеция H_t=54 дала верх 2.20-2.42, но просадила низ до 2.7-3.4.
# Низ восстанавливается укорочением плеч (44->34 дало 3.08->2.88). Двумерно.
CASES = []
for ha in (26, 30, 34):
    for wb in (18, 22, 26):
        CASES.append(("T_a%d_b%d" % (ha, wb),
                      dict(H_t=54.0, H_a=float(ha), Wb_t=float(wb), t_sub=0.8)))
for ht in (48, 50):
    for ha in (28, 32):
        CASES.append(("T_h%d_a%d" % (ht, ha),
                      dict(H_t=float(ht), H_a=float(ha), Wb_t=22.0, t_sub=0.8)))
CASES.append(("T_best_la24", dict(H_t=54.0, H_a=30.0, Wb_t=22.0, L_a=24.0, t_sub=0.8)))
CASES.append(("T_best_la36", dict(H_t=54.0, H_a=30.0, Wb_t=22.0, L_a=36.0, t_sub=0.8)))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fr4c.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\fr4c.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("T_'))
