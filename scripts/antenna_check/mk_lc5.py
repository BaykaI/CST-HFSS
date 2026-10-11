src = open(r"C:\WORK\antenna_check\lc2.py", encoding="utf-8").read()
s = src.replace(r"cst_run\lc2", r"cst_run\lc5")
start = s.index('# Контур работает'); end = s.index('for f in ci.running_design_environments():')
new = '''# Нижний резонанс на 823 - край полосы. Центрировать к 890: расширение
# основания поднимает нижний участок (32->742-943, 34->744-986, 36->751-1037).
B = dict(Wb_t=32.0, Wt_t=58.0, H_t=80.0, w_a=10.0, H_a=26.0, L_a=30.0,
         t_sub=0.8, f_l=5.0, m_a=4.0, m_p=1.4)
CASES = []
for wb in (34, 36, 38, 40):
    for ha in (22, 26):
        d = dict(B); d["Wb_t"] = float(wb); d["H_a"] = float(ha)
        CASES.append(("H_b%d_a%d" % (wb, ha), d))
for wb in (36, 38):
    for ht in (76, 84):
        d = dict(B); d["Wb_t"] = float(wb); d["H_t"] = float(ht)
        CASES.append(("H_b%d_h%d" % (wb, ht), d))
for mp in (1.1, 1.8):
    d = dict(B); d["Wb_t"] = 36.0; d["m_p"] = mp
    CASES.append(("H_mp%.1f" % mp, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\lc5.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\lc5.py", encoding="utf-8").read())
print("ok, вариантов:", s.count('("H_'))
