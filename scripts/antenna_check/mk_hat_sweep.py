import re
src = open(r"C:\WORK\antenna_check\plate_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\plate.cst", r"cst_run\hat.cst")
s = s.replace(r"cst_run\plate_sweep", r"cst_run\hat_sweep")
s = s.replace('"pl%d.cst"', '"ht%d.cst"')
s = s.replace('FULL = dict(H_pl=85.0, W_bot=8.0, W_top=90.0, h_gap=1.5, D_gnd=140.0, t_pl=0.4)',
              'FULL = dict(H_v=100.0, W_bot=15.0, W_top=100.0, D_hat=120.0, h_gap=1.5,\n'
              '            D_gnd=140.0, t_pl=0.4)')
# заменить блок определения вариантов
start = s.index('CASES  = [("S_H%d"')
end   = s.index('for f in ci.running_design_environments():')
new = '''CASES  = [("H_h%d" % h, dict(H_v=float(h))) for h in (70, 85, 130, 145)]
CASES += [("H_hat%d" % d, dict(D_hat=float(d))) for d in (60, 90, 140)]
CASES += [("H_wt%d" % w, dict(W_top=float(w))) for w in (40, 70, 140)]
CASES += [("H_wb%d" % w, dict(W_bot=float(w))) for w in (5, 40)]
CASES += [("H_g%.1f" % g, dict(h_gap=g)) for g in (0.8, 3.0)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\hat_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов в серии:", s.count('CASES +=')*1 + 1)
print("SRC ok:", r"hat.cst" in s, "| FULL ok:", "D_hat=120.0" in s)
