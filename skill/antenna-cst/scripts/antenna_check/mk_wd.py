# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\fb.py", encoding="utf-8").read()
s = s.replace(r"cst_run\fb", r"cst_run\wd").replace('"f5%d.cst" % wid', '"w6%d.cst" % wid')
start = s.index("# Согласование геометрией"); end = s.index("for f in ci.running_design_environments():")
new = '''# Узкое место - ширина ВЕРХНЕЙ полосы (макс 249 МГц при нужных 280), в нижней
# двукратный запас. При малом зазоре виден отдельный третий резонанс на 2,7 ГГц.
# Свожу его вниз шириной трапеции, чтобы он слился с верхней полосой - штатный
# приём расширения полосы у пластинчатых монополей. Габарит Ø140 даёт до ~138 мм.
B = dict(FULL)
CASES = []
for wt in (70.0, 82.0, 94.0, 106.0):
    d = dict(B); d["Wt_t"] = wt; CASES.append(("D_wt%.0f" % wt, d))
for wt in (82.0, 106.0):
    for hg in (1.0, 2.0):
        d = dict(B); d["Wt_t"] = wt; d["h_gap"] = hg
        CASES.append(("D_wt%.0f_hg%.1f" % (wt, hg), d))
for wt, ht in ((82.0, 70.0), (82.0, 90.0), (106.0, 70.0), (106.0, 90.0)):
    d = dict(B); d["Wt_t"] = wt; d["H_t"] = ht
    CASES.append(("D_wt%.0f_ht%.0f" % (wt, ht), d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\wd.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\wd.py", encoding="utf-8").read())
print("готово, вариантов: 12")
