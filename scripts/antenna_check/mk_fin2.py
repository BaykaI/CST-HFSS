src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\fin2")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Низ решён (1.74 при Wb_t=44). Верх ограничивает: участок 204-243 МГц при
# нужных 280. Узкий верх трапеции расширяет его (62 -> 243 МГц, 68 -> 204).
B = dict(Wb_t=44.0, Wt_t=74.4, H_t=83.7, w_a=10.0, H_a=26.0, L_a=30.0, t_sub=0.8)
CASES = []
for wt in (52, 58, 64, 70):
    d = dict(B); d["Wt_t"] = float(wt)
    CASES.append(("L_wt%d" % wt, d))
for wt in (58, 64):
    for ht in (76, 90):
        d = dict(B); d["Wt_t"] = float(wt); d["H_t"] = float(ht)
        CASES.append(("L_w%d_h%d" % (wt, ht), d))
for wb in (38, 50):
    d = dict(B); d["Wt_t"] = 58.0; d["Wb_t"] = float(wb)
    CASES.append(("L_wb%d" % wb, d))
for wa in (14, 20):
    d = dict(B); d["Wt_t"] = 58.0; d["w_a"] = float(wa)
    CASES.append(("L_wa%d" % wa, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fin2.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\fin2.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("L_'))
