src = open(r"C:\WORK\antenna_check\flat_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\flat.cst", r"cst_run\flatfr4.cst")
s = s.replace(r"cst_run\flat_sweep", r"cst_run\fr4sweep")
s = s.replace('"fl%d.cst"', '"f4%d.cst"')
s = s.replace("FULL = dict(Wb_t=6.0, Wt_t=48.0, H_t=40.0, w_a=5.0, H_a=46.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0)",
              "FULL = dict(Wb_t=24.0, Wt_t=48.0, H_t=48.0, w_a=8.0, H_a=40.0,\n"
              "            L_a=30.0, h_gap=1.5, D_gnd=140.0, t_sub=1.6)")
start = s.index('# Верх почти взят'); end = s.index('for f in ci.running_design_environments():')
new = '''# На стеклотекстолите низ уже проходит (2.36), верхняя мода уехала с 1850 на
# 1462 - замедление в подложке, eps_eff ~1.6. Уменьшаю трапецию в 0.79 раза,
# плечи не трогаю, чтобы не сбить низ.
CASES = [("R_ref", {})]
for ht in (34, 38, 42, 46):
    for wt in (38, 44, 48):
        CASES.append(("R_h%d_w%d" % (ht, wt), dict(H_t=float(ht), Wt_t=float(wt))))
CASES += [("R_h38_w44_wa%d" % w, dict(H_t=38.0, Wt_t=44.0, w_a=float(w))) for w in (6, 10)]
CASES += [("R_h38_w44_Wb%d" % v, dict(H_t=38.0, Wt_t=44.0, Wb_t=float(v))) for v in (18, 30)]
CASES += [("R_t08", dict(t_sub=0.8)), ("R_t16_h38_w44", dict(H_t=38.0, Wt_t=44.0))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\fr4sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("R_'))
