src = open(r"C:\WORK\antenna_check\flat_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\flat_sweep", r"cst_run\flat2")
start = s.index('# Верх почти взят'); end = s.index('for f in ci.running_design_environments():')
new = '''# Верх взят: w_a=8 даёт 2.09 при цели 2.4. Низ стоит на 3.16 - суммарный путь
# трапеция+плечи должен быть ~83 мм для 890 МГц, сейчас 40+60=100. Укорачиваю
# плечи до суммы ~43 мм, ширину плеча держу 8 (лучшая для верха).
CASES = []
for ha in (18, 22, 26, 30):
    for la in (10, 16, 22):
        CASES.append(("P_h%d_l%d" % (ha, la), dict(H_a=float(ha), L_a=float(la), w_a=8.0)))
CASES += [("P_h22_l16_wa%d" % w, dict(H_a=22.0, L_a=16.0, w_a=float(w))) for w in (6, 10, 14)]
CASES += [("P_h26_l16_Ht%d" % v, dict(H_a=26.0, L_a=16.0, w_a=8.0, H_t=float(v))) for v in (34, 44)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\flat2.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("P_'))
