src = open(r"C:\WORK\antenna_check\trap_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\trap_sweep", r"cst_run\trap2")
start = s.index('# Нижний резонанс'); end = s.index('for f in ci.running_design_environments():')
new = '''# Размах меандра 2.0 впервые дал согласование в верхней полосе (1771-1872).
# Зависимость монотонная - иду дальше вниз и компенсирую нижнюю полосу длиной
# дальних вибраторов.
CASES  = [("V_a%.1f" % a, dict(a_mea=a)) for a in (0.8, 1.2, 1.6, 2.0, 2.4)]
CASES += [("V_a1.5_Llo%d" % L, dict(a_mea=1.5, L_lo=float(L))) for L in (34, 38, 44)]
CASES += [("V_a1.2_Llo%d" % L, dict(a_mea=1.2, L_lo=float(L))) for L in (34, 40)]
CASES += [("V_a1.5_w%.1f" % w, dict(a_mea=1.5, w_mea=w)) for w in (0.4, 1.2)]
CASES += [("V_a1.5_p%.1f" % p, dict(a_mea=1.5, p_mea=p)) for p in (1.2, 2.4)]
CASES += [("V_a1.5_Lhi%d" % L, dict(a_mea=1.5, L_hi=float(L))) for L in (24, 32)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\trap2.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("V_'))
