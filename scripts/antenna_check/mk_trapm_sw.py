src = open(r"C:\WORK\antenna_check\trap_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\trap.cst", r"cst_run\trapm.cst")
s = s.replace(r"cst_run\trap_sweep", r"cst_run\trapm_sweep")
s = s.replace('"tr%d.cst"', '"tm%d.cst"')
s = s.replace("FULL = dict(Lb=95.0, Wb=12.0, Lg=10.0, w_f=1.2, w_s=3.0, s_gap=1.0,\n"
              "            L_hi=28.0, L_lo=30.0, a_mea=3.5, p_mea=1.8, w_mea=0.8,\n"
              "            g_f=1.0, D_gnd=140.0)",
              "FULL = dict(Lb=105.0, Wb=20.0, Lg=10.0, w_f=1.2, w_s=3.0, s_gap=1.0,\n"
              "            L_ser=8.0, w_ser=0.5, L_st=6.0, w_st=1.5, z_st=3.0,\n"
              "            L_hi=28.0, L_lo=30.0, a_mea=1.5, p_mea=1.2, w_mea=0.8,\n"
              "            g_f=1.0, D_gnd=140.0)")
start = s.index('# Нижний резонанс'); end = s.index('for f in ci.running_design_environments():')
new = '''# Печатное согласующее звено: последовательный узкий отрезок (индуктивность) и
# поперечный разомкнутый шлейф (ёмкость). Оба - просто дорожки.
CASES  = [("X_none", dict(L_st=0.5, w_ser=1.2))]          # контроль: без согласования
CASES += [("X_Lst%d" % v, dict(L_st=float(v))) for v in (2, 4, 6, 9, 12)]
CASES += [("X_wser%.1f" % v, dict(w_ser=v)) for v in (0.3, 0.8, 1.5)]
CASES += [("X_Lser%d" % v, dict(L_ser=float(v))) for v in (4, 12, 16)]
CASES += [("X_zst%d" % v, dict(z_st=float(v))) for v in (1, 5))]
CASES += [("X_wst%.1f" % v, dict(w_st=v)) for v in (0.8, 3.0)]
CASES += [("X_Lst9_wser03", dict(L_st=9.0, w_ser=0.3)),
          ("X_Lst12_Lser12", dict(L_st=12.0, L_ser=12.0))]

'''
s = s[:start] + new.replace("(1, 5))]", "(1, 5)]") + s[end:]
open(r"C:\WORK\antenna_check\trapm_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("X_'))
