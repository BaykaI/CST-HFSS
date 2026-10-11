src = open(r"C:\WORK\antenna_check\trap_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\trap.cst", r"cst_run\trapw.cst")
s = s.replace(r"cst_run\trap_sweep", r"cst_run\trapw_sweep")
s = s.replace('"tr%d.cst"', '"tw%d.cst"')
s = s.replace("FULL = dict(Lb=95.0, Wb=12.0, Lg=10.0, w_f=1.2, w_s=3.0, s_gap=1.0,",
              "FULL = dict(Lb=95.0, Wb=40.0, Lg=10.0, w_f=1.2, w_s=3.0,\n"
              "            w_hi=3.0, w_lo=3.0, s_gap=1.0,")
start = s.index('# Нижний резонанс'); end = s.index('for f in ci.running_design_environments():')
new = '''# Ширины секций развязаны. Дальние вибраторы (нижняя полоса) можно ширить для
# полосы, не трогая ближние, от которых зависит настройка запирающего контура.
CASES  = [("U_ref", {})]
CASES += [("U_lo%d" % w, dict(w_lo=float(w))) for w in (6, 10, 14, 18)]
CASES += [("U_hi%d" % w, dict(w_hi=float(w))) for w in (6, 10, 14)]
CASES += [("U_lo14_hi%d" % w, dict(w_lo=14.0, w_hi=float(w))) for w in (3, 6, 10)]
CASES += [("U_lo18_hi6_Llo%d" % L, dict(w_lo=18.0, w_hi=6.0, L_lo=float(L))) for L in (24, 28)]
CASES += [("U_lo14_hi6_Lhi%d" % L, dict(w_lo=14.0, w_hi=6.0, L_hi=float(L))) for L in (24, 32)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\trapw_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("U_'))
