src = open(r"C:\WORK\antenna_check\flat_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\flat_sweep", r"cst_run\flat3")
start = s.index('# Верх почти взят'); end = s.index('for f in ci.running_design_environments():')
new = '''# H_a=46 дал верх 2.09 при низе 3.67; H_a=30 дал низ 3.16 при верхе 3.60.
# Оптимум между ними, я его проскочил. Считаю середину с шагом 4 мм.
CASES = []
for ha in (32, 36, 40, 44):
    for la in (24, 30):
        CASES.append(("M_h%d_l%d" % (ha, la), dict(H_a=float(ha), L_a=float(la), w_a=8.0)))
CASES += [("M_h%d_wa%d" % (ha, w), dict(H_a=float(ha), L_a=30.0, w_a=float(w)))
          for ha in (36, 40) for w in (6, 10)]
CASES += [("M_h40_l30_Ht%d" % v, dict(H_a=40.0, L_a=30.0, w_a=8.0, H_t=float(v))) for v in (36, 44)]
CASES += [("M_h40_l30_Wt%d" % v, dict(H_a=40.0, L_a=30.0, w_a=8.0, Wt_t=float(v))) for v in (42, 54)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\flat3.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("M_'))
