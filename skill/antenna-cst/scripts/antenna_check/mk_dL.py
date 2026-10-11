src = open(r"C:\WORK\antenna_check\tee_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\tee.cst", r"cst_run\dualL.cst")
s = s.replace(r"cst_run\tee_sweep", r"cst_run\dualL_sweep")
s = s.replace('"tt%d.cst"', '"dl%d.cst"')
s = s.replace('FULL = dict(W_stem=20.0, H_stem=60.0, W_bar=130.0, H_bar=40.0, h_gap=1.5,\n            D_gnd=140.0, t_pl=0.4)',
              'FULL = dict(Wa=30.0, Ha=60.0, La=40.0, Ta=25.0,\n'
              '            Wb=15.0, Hb=30.0, Lb=15.0, Tb=12.0,\n'
              '            h_gap=1.5, D_gnd=140.0, t_pl=0.4)')
# цель смягчена до 2.4-2.5, поэтому в отчёт добавляю запас до 2.5
s = s.replace('out["objective"]=round(max(out["low"],out["high"]),3)',
              'out["objective"]=round(max(out["low"],out["high"]),3)\n'
              '    out["goal_2_5"] = out["objective"] <= 2.5')
start = s.index('# габарит'); end = s.index('for f in ci.running_design_environments():')
new = '''# Цель смягчена: КСВН <= 2.4-2.5 на краях полос, как в опубликованных конструкциях.
# Это открывает узкие ветви и меньшие размеры, недоступные при строгой двойке.
CASES  = [("D_base", {})]
CASES += [("D_La%d" % L, dict(La=float(L))) for L in (25, 40, 55, 70)]
CASES += [("D_Ha%d" % h, dict(Ha=float(h))) for h in (45, 75, 90)]
CASES += [("D_Wa%d" % w, dict(Wa=float(w))) for w in (8, 15, 45, 60)]
CASES += [("D_Ta%d" % t, dict(Ta=float(t))) for t in (6, 12, 40)]
CASES += [("D_Lb%d" % L, dict(Lb=float(L))) for L in (5, 25, 35)]
CASES += [("D_Hb%d" % h, dict(Hb=float(h))) for h in (20, 40, 50)]
CASES += [("D_Wb%d" % w, dict(Wb=float(w))) for w in (5, 8, 25)]
CASES += [("D_Tb%d" % t, dict(Tb=float(t))) for t in (5, 20)]
CASES += [("D_g%.1f" % g, dict(h_gap=g)) for g in (0.8, 3.0)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\dualL_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов в серии:", s.count('("D_'))
