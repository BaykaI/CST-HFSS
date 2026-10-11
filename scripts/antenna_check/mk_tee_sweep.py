src = open(r"C:\WORK\antenna_check\plate_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\plate.cst", r"cst_run\tee.cst")
s = s.replace(r"cst_run\plate_sweep", r"cst_run\tee_sweep")
s = s.replace('"pl%d.cst"', '"tt%d.cst"')
s = s.replace('FULL = dict(H_pl=85.0, W_bot=8.0, W_top=90.0, h_gap=1.5, D_gnd=140.0, t_pl=0.4)',
              'FULL = dict(W_stem=20.0, H_stem=60.0, W_bar=130.0, H_bar=40.0, h_gap=1.5,\n'
              '            D_gnd=140.0, t_pl=0.4)')
start = s.index('CASES  = [("S_H%d"'); end = s.index('for f in ci.running_design_environments():')
new = '''# габарит: ширина <= 140, полная высота h_gap+H_stem+H_bar <= 150
CASES  = [("T_hs%d" % h, dict(H_stem=float(h))) for h in (40, 60, 80, 100)]
CASES += [("T_hb%d" % h, dict(H_bar=float(h), H_stem=float(min(100, 145-h)))) for h in (20, 60, 90)]
CASES += [("T_wb%d" % w, dict(W_bar=float(w))) for w in (70, 100, 140)]
CASES += [("T_ws%d" % w, dict(W_stem=float(w))) for w in (8, 40, 70)]
CASES += [("T_g%.1f" % g, dict(h_gap=g)) for g in (0.8, 3.0)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\tee_sweep.py", "w", encoding="utf-8").write(s)
print("готово, вариантов:", s.count('("T_'))
