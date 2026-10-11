src = open(r"C:\WORK\antenna_check\trap_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\trap.cst", r"cst_run\coup.cst")
s = s.replace(r"cst_run\trap_sweep", r"cst_run\coup_sweep")
s = s.replace('"tr%d.cst"', '"cp%d.cst"')
s = s.replace("FULL = dict(Lb=95.0, Wb=12.0, Lg=10.0, w_f=1.2, w_s=3.0, s_gap=1.0,\n"
              "            L_hi=28.0, L_lo=30.0, a_mea=3.5, p_mea=1.8, w_mea=0.8,\n"
              "            g_f=1.0, D_gnd=140.0)",
              "FULL = dict(Lb=110.0, Wb=30.0, Lg=10.0, g_f=1.0, w_c=2.0, L_c=22.0,\n"
              "            g_c=0.5, w_r=3.0, L_sh=8.0, w_hi=4.0, w_lo=4.0,\n"
              "            L_hi=30.0, L_lo=34.0, s_gap=1.0, a_mea=1.5, p_mea=1.2,\n"
              "            w_mea=0.8, D_gnd=140.0)")
start = s.index('# Нижний резонанс'); end = s.index('for f in ci.running_design_environments():')
new = '''# Связи нет: зазор 0.5 мм при фольге 0.2 мм даёт доли пФ. Ключевые параметры -
# зазор (квадратично) и длина участка связи (линейно). Плюс ширина полоски.
CASES  = [("C_g%.1f_L%d" % (g, L), dict(g_c=g, L_c=float(L)))
          for g in (0.2, 0.35, 0.5) for L in (22, 40, 60)]
CASES += [("C_wc%.1f" % w, dict(w_c=w, g_c=0.2, L_c=40.0)) for w in (1.0, 4.0, 8.0)]
CASES += [("C_Lsh%d" % v, dict(L_sh=float(v), g_c=0.2, L_c=40.0)) for v in (4, 14, 20)]
CASES += [("C_g02_L80", dict(g_c=0.2, L_c=80.0)),
          ("C_g02_L60_wc6", dict(g_c=0.2, L_c=60.0, w_c=6.0))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\coup_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("C_'))
