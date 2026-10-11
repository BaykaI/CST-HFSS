src = open(r"C:\WORK\antenna_check\trap_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\trap.cst", r"cst_run\flat.cst")
s = s.replace(r"cst_run\trap_sweep", r"cst_run\flat_sweep")
s = s.replace('"tr%d.cst"', '"fl%d.cst"')
s = s.replace("FULL = dict(Lb=95.0, Wb=12.0, Lg=10.0, w_f=1.2, w_s=3.0, s_gap=1.0,\n"
              "            L_hi=28.0, L_lo=30.0, a_mea=3.5, p_mea=1.8, w_mea=0.8,\n"
              "            g_f=1.0, D_gnd=140.0)",
              "FULL = dict(Wb_t=6.0, Wt_t=48.0, H_t=40.0, w_a=5.0, H_a=46.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0)")
s = s.replace('out["objective"]=round(max(out["low"],out["high"]),3)',
              'out["objective"]=round(max(out["low"],out["high"]),3)\n'
              '    out["goal_2_4"] = out["objective"] <= 2.4')
start = s.index('# Нижний резонанс'); end = s.index('for f in ci.running_design_environments():')
new = '''# Верх почти взят (2.63, резонанс 1834). Низ на 758 вместо 890 - плечи длинны
# примерно на 15 %. Укорачиваю их, трапецию трогаю отдельно.
CASES  = [("N_base", {})]
CASES += [("N_Ha%d" % v, dict(H_a=float(v))) for v in (30, 34, 38, 42)]
CASES += [("N_La%d" % v, dict(L_a=float(v))) for v in (12, 18, 24)]
CASES += [("N_Ha36_La%d" % v, dict(H_a=36.0, L_a=float(v))) for v in (14, 20, 26)]
CASES += [("N_Ht%d" % v, dict(H_t=float(v))) for v in (32, 46, 52)]
CASES += [("N_Wt%d" % v, dict(Wt_t=float(v))) for v in (36, 60, 72)]
CASES += [("N_wa%d" % v, dict(w_a=float(v))) for v in (3, 8, 12)]
CASES += [("N_Wb%d" % v, dict(Wb_t=float(v))) for v in (3, 12)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\flat_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("N_'))
