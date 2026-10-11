src = open(r"C:\WORK\antenna_check\pcb_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\pcb.cst", r"cst_run\trap.cst")
s = s.replace(r"cst_run\pcb_sweep", r"cst_run\trap_sweep")
s = s.replace('"pb%d.cst"', '"tr%d.cst"')
s = s.replace("FULL = dict(H1=14.0, L1=28.0, H2=12.0, L2=26.0, H3=12.0, L3=22.0,\n"
              "            w_tr=3.0, Wb=70.0, Hb=45.0, h_gap=1.5, D_gnd=140.0)",
              "FULL = dict(Lb=95.0, Wb=12.0, Lg=10.0, w_f=1.2, w_s=3.0, s_gap=1.0,\n"
              "            L_hi=28.0, L_lo=30.0, a_mea=3.5, p_mea=1.8, w_mea=0.8,\n"
              "            g_f=1.0, D_gnd=140.0)")
s = s.replace('out["objective"]=round(max(out["low"],out["high"]),3)',
              'out["objective"]=round(max(out["low"],out["high"]),3)\n'
              '    out["goal_2_4"] = out["objective"] <= 2.4')
start = s.index('# длина пути'); end = s.index('for f in ci.running_design_environments():')
new = '''# Нижний резонанс попал сразу (886 МГц). Верхний стоит на 2525 - ближние вибраторы
# 28 мм коротки, нужно ~38. Меандр задаёт частоту запирания, её тоже подбираем.
CASES  = [("W_base", {})]
CASES += [("W_Lhi%d" % v, dict(L_hi=float(v))) for v in (32, 36, 38, 42, 46)]
CASES += [("W_Llo%d" % v, dict(L_lo=float(v))) for v in (22, 26, 36, 42)]
CASES += [("W_amea%.1f" % v, dict(a_mea=v)) for v in (2.0, 5.0, 7.0)]
CASES += [("W_pmea%.1f" % v, dict(p_mea=v)) for v in (1.2, 2.6)]
CASES += [("W_wmea%.1f" % v, dict(w_mea=v)) for v in (0.4, 1.5)]
CASES += [("W_ws%.1f" % v, dict(w_s=v)) for v in (1.5, 4.5)]
CASES += [("W_Lhi38_Llo26", dict(L_hi=38.0, L_lo=26.0)),
          ("W_Lhi38_amea5", dict(L_hi=38.0, a_mea=5.0))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\trap_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("W_'))
