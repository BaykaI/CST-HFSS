src = open(r"C:\WORK\antenna_check\tee_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\tee.cst", r"cst_run\pcb.cst")
s = s.replace(r"cst_run\tee_sweep", r"cst_run\pcb_sweep")
s = s.replace('"tt%d.cst"', '"pb%d.cst"')
s = s.replace('FULL = dict(W_stem=20.0, H_stem=60.0, W_bar=130.0, H_bar=40.0, h_gap=1.5,\n            D_gnd=140.0, t_pl=0.4)',
              'FULL = dict(H1=14.0, L1=28.0, H2=12.0, L2=26.0, H3=12.0, L3=22.0,\n'
              '            w_tr=3.0, Wb=70.0, Hb=45.0, h_gap=1.5, D_gnd=140.0)')
s = s.replace('out["objective"]=round(max(out["low"],out["high"]),3)',
              'out["objective"]=round(max(out["low"],out["high"]),3)\n'
              '    out["goal_2_5"] = out["objective"] <= 2.5')
start = s.index('# габарит'); end = s.index('for f in ci.running_design_environments():')
new = '''# длина пути длинной ветви H1+L1+H2+L2 задаёт нижнюю полосу (нужно ~84 мм в воздухе,
# на FR4 меньше), короткой H3+L3 - верхнюю (~40 мм). Ширина дорожки задаёт полосу.
CASES  = [("P_base", {})]
CASES += [("P_L1_%d" % v, dict(L1=float(v))) for v in (20, 24, 32, 36)]
CASES += [("P_L2_%d" % v, dict(L2=float(v))) for v in (18, 22, 30, 34)]
CASES += [("P_H1_%d" % v, dict(H1=float(v))) for v in (8, 20, 26)]
CASES += [("P_L3_%d" % v, dict(L3=float(v))) for v in (12, 17, 27, 32)]
CASES += [("P_H3_%d" % v, dict(H3=float(v))) for v in (6, 18)]
CASES += [("P_wtr%d" % v, dict(w_tr=float(v))) for v in (1, 6, 10)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\pcb_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("P_'))
