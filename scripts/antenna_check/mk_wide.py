src = open(r"C:\WORK\antenna_check\trap_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\trap_sweep", r"cst_run\wide")
start = s.index('# Нижний резонанс'); end = s.index('for f in ci.running_design_environments():')
new = '''# Измеренная добротность Q=9.6 даёт полосу 7.4% при нужных 15.2% - излучатель
# ровно вдвое узок. Q снижается расширением проводников: вибраторы 3 мм на плате
# 12 мм это очень тонко. Ширю всё, сохраняя длины (они задают частоты).
CASES  = [("Y_ref", {})]
CASES += [("Y_ws%d_Wb%d" % (w, b), dict(w_s=float(w), Wb=float(b)))
          for w, b in ((5, 16), (8, 22), (12, 30), (16, 38), (22, 50))]
CASES += [("Y_ws8_Wb30", dict(w_s=8.0, Wb=30.0)),
          ("Y_ws12_Wb22", dict(w_s=12.0, Wb=22.0))]
# длины подстраиваются, т.к. широкие проводники сдвигают резонанс вниз
CASES += [("Y_ws12_Llo%d" % L, dict(w_s=12.0, Wb=30.0, L_lo=float(L))) for L in (22, 26)]
CASES += [("Y_ws12_Lhi%d" % L, dict(w_s=12.0, Wb=30.0, L_hi=float(L))) for L in (22, 25)]
CASES += [("Y_ws16_Llo24", dict(w_s=16.0, Wb=38.0, L_lo=24.0, L_hi=24.0))]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\wide_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("Y_'))
