src = open(r"C:\WORK\antenna_check\fr4sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\fr4sweep", r"cst_run\up2")
start = s.index('# На стеклотекстолите низ'); end = s.index('for f in ci.running_design_environments():')
new = '''# Короткие плечи подняли низ на место (710-986, КСВН 1.92), но верх уехал вверх
# (2011-2251). Возвращаю верх высотой трапеции: при 96 мм он уже 2.79.
B = dict(Wb_t=38.0, Wt_t=58.0, H_t=90.0, w_a=10.0, H_a=12.0, L_a=20.0, t_sub=0.8)
CASES = []
for ht in (100, 108, 116, 124):
    for ha in (12, 16):
        d = dict(B); d["H_t"] = float(ht); d["H_a"] = float(ha)
        CASES.append(("B_h%d_a%d" % (ht, ha), d))
for wt in (52, 64):
    d = dict(B); d["H_t"] = 108.0; d["Wt_t"] = float(wt)
    CASES.append(("B_wt%d" % wt, d))
for wb in (32, 44):
    d = dict(B); d["H_t"] = 108.0; d["Wb_t"] = float(wb)
    CASES.append(("B_wb%d" % wb, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\up2.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\up2.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("B_'))
