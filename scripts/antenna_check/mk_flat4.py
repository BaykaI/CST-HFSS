src = open(r"C:\WORK\antenna_check\flat_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\flat_sweep", r"cst_run\flat4")
start = s.index('# Верх почти взят'); end = s.index('for f in ci.running_design_environments():')
new = '''# Резонанс низа стоит в полосе (847-893 МГц), но мелкий: -6 дБ. Дело в
# согласовании, а не в длине. Ширина трапеции у питания Wb_t монотонно улучшает
# низ (3->6->12 даёт 3.99->3.68->3.18), на 12 я остановился. Иду дальше.
CASES = []
for wb in (12, 18, 24, 30):
    for ha in (32, 40):
        CASES.append(("W_b%d_h%d" % (wb, ha), dict(Wb_t=float(wb), H_a=float(ha), w_a=8.0)))
CASES += [("W_b%d_h36" % wb, dict(Wb_t=float(wb), H_a=36.0, w_a=8.0)) for wb in (16, 20, 26)]
CASES += [("W_b20_h36_Ht%d" % v, dict(Wb_t=20.0, H_a=36.0, w_a=8.0, H_t=float(v))) for v in (34, 46)]
CASES += [("W_b20_h36_Wt%d" % v, dict(Wb_t=20.0, H_a=36.0, w_a=8.0, Wt_t=float(v))) for v in (42, 56)]
CASES += [("W_b20_h36_g%.1f" % g, dict(Wb_t=20.0, H_a=36.0, w_a=8.0, h_gap=g)) for g in (0.8, 3.0)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\flat4.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("W_'))
