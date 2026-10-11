src = open(r"C:\WORK\antenna_check\plate_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\plate_sweep", r"cst_run\shrink")
s = s.replace('"pl%d.cst"', '"sh%d.cst"')
s = s.replace('out["objective"]=round(max(out["low"],out["high"]),3)',
              'out["objective"]=round(max(out["low"],out["high"]),3)\n'
              '    out["goal_2_4"] = out["objective"] <= 2.4')
start = s.index('CASES  = [("S_H%d"'); end = s.index('for f in ci.running_design_environments():')
new = '''# Рабочая пластина 200x212 даёт 1.84/1.68 при цели 2.0. Цель смягчена до 2.4,
# значит запас по согласованию можно обменять на размер. Габарит: <=140 в ширину
# (диаметр цилиндра) и <=150 в высоту.
def sc(k):
    return dict(H_pl=round(200*k,1), W_top=round(212*k,1), W_bot=round(19*k,1))
CASES  = [("Z_k%02d" % int(k*100), sc(k)) for k in (0.65, 0.72, 0.80, 0.88, 1.00)]
# ширина ограничена жёстче высоты - пробую непропорциональное сжатие
CASES += [("Z_w140_h%d" % h, dict(H_pl=float(h), W_top=140.0, W_bot=13.0)) for h in (110, 130, 150)]
CASES += [("Z_h150_w%d" % w, dict(H_pl=150.0, W_top=float(w), W_bot=13.0)) for w in (90, 115, 140)]
CASES += [("Z_wb%d" % b, dict(H_pl=150.0, W_top=140.0, W_bot=float(b))) for b in (6, 25, 40)]
CASES += [("Z_g%.1f" % g, dict(H_pl=150.0, W_top=140.0, W_bot=13.0, h_gap=g)) for g in (0.8, 3.0, 6.0)]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\shrink_sweep.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("Z_'))
