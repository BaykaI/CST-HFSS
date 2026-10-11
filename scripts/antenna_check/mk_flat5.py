src = open(r"C:\WORK\antenna_check\flat_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\flat_sweep", r"cst_run\flat5")
start = s.index('# Верх почти взят'); end = s.index('for f in ci.running_design_environments():')
new = '''# Обе полосы сошлись: W_b24_h40 даёт 2.59/2.55. Зазор 3 мм даёт верх 1.93.
# Доводка вокруг этой области с учётом зазора, который оказался сильным рычагом.
CASES = []
for wb in (20, 24, 28):
    for ha in (36, 40, 44):
        CASES.append(("F_b%d_h%d" % (wb, ha), dict(Wb_t=float(wb), H_a=float(ha), w_a=8.0)))
for g in (2.0, 2.5, 3.0):
    for wb in (20, 24):
        CASES.append(("F_b%d_g%.1f" % (wb, g), dict(Wb_t=float(wb), H_a=40.0, w_a=8.0, h_gap=g)))
CASES += [("F_b24_h40_Ht%d" % v, dict(Wb_t=24.0, H_a=40.0, w_a=8.0, H_t=float(v))) for v in (44, 48)]
CASES += [("F_b24_h40_g25_Ht46", dict(Wb_t=24.0, H_a=40.0, w_a=8.0, h_gap=2.5, H_t=46.0)),
          ("F_b22_h38_g22", dict(Wb_t=22.0, H_a=38.0, w_a=8.0, h_gap=2.2))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\flat5.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("F_'))
