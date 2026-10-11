src = open(r"C:\WORK\antenna_check\pcb_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\pcb.cst", r"cst_run\pifa.cst")
s = s.replace(r"cst_run\pcb_sweep", r"cst_run\pifa_sweep")
s = s.replace('"pb%d.cst"', '"pf%d.cst"')
s = s.replace("FULL = dict(H1=14.0, L1=28.0, H2=12.0, L2=26.0, H3=12.0, L3=22.0,\n"
              "            w_tr=3.0, Wb=70.0, Hb=45.0, h_gap=1.5, D_gnd=140.0)",
              "FULL = dict(Lp=38.0, Wp=25.0, h_p=6.0, y_slot=12.0, L_slot=30.0,\n"
              "            g_slot=1.5, x_s=3.0, w_s=4.0, x_f=11.0, D_gnd=140.0)")
start = s.index('# длина пути'); end = s.index('for f in ci.running_design_environments():')
new = '''# Резонанс встал на 1126 МГц вместо 890 - нужен более длинный путь тока.
# Высота h_p - главный рычаг полосы, x_f (расстояние до закоротки) - согласования.
CASES  = [("F_base", {})]
CASES += [("F_Lp%d" % v, dict(Lp=float(v))) for v in (44, 52, 60, 70)]
CASES += [("F_Wp%d" % v, dict(Wp=float(v))) for v in (32, 40, 50)]
CASES += [("F_h%d" % v, dict(h_p=float(v))) for v in (3, 10, 15, 20)]
CASES += [("F_xf%d" % v, dict(x_f=float(v))) for v in (8, 15, 20, 26)]
CASES += [("F_Ls%d" % v, dict(L_slot=float(v))) for v in (20, 35)]
CASES += [("F_ys%d" % v, dict(y_slot=float(v))) for v in (6, 18)]
CASES += [("F_big", dict(Lp=60.0, Wp=40.0, h_p=15.0, L_slot=50.0)),
          ("F_big2", dict(Lp=70.0, Wp=50.0, h_p=20.0, L_slot=60.0, x_f=15.0))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\pifa_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("F_'))
