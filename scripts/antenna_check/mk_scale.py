src = open(r"C:\WORK\antenna_check\trapw_sweep.py", encoding="utf-8").read()
s = src.replace(r"cst_run\trapw_sweep", r"cst_run\bigtrap")
start = s.index('# Ширины секций развязаны'); end = s.index('for f in ci.running_design_environments():')
new = '''# Габарит разрешён до 140 x 150, а плата была 95 x 12..40 - треть площади.
# Полоса пропорциональна объёму, добротность надо снизить вдвое. Расту в размер,
# сохраняя пропорции: плата, ширины вибраторов и зазоры масштабируются вместе.
def big(Wb, wl, wh, sg, Lhi, Llo):
    return dict(Wb=float(Wb), w_lo=float(wl), w_hi=float(wh), s_gap=float(sg),
                L_hi=float(Lhi), L_lo=float(Llo))
CASES = [
    ("B_ref",    big(40, 3, 3, 1, 28, 30)),
    ("B_w60",    big(60, 10, 10, 2, 28, 30)),
    ("B_w80",    big(80, 16, 16, 3, 26, 28)),
    ("B_w100",   big(100, 22, 22, 4, 24, 26)),
    ("B_w120",   big(120, 30, 30, 5, 22, 24)),
    ("B_w130",   big(130, 36, 36, 6, 20, 22)),
    # длины под уточнение: широкие проводники тянут резонанс вниз
    ("B_w100_L30", big(100, 22, 22, 4, 30, 32)),
    ("B_w100_L20", big(100, 22, 22, 4, 20, 22)),
    ("B_w120_L28", big(120, 30, 30, 5, 28, 30)),
    ("B_w120_L18", big(120, 30, 30, 5, 18, 20)),
    # несимметрично: широкая нижняя секция, умеренная верхняя
    ("B_lo30_hi10", big(100, 30, 10, 3, 26, 28)),
    ("B_lo36_hi16", big(120, 36, 16, 4, 24, 26)),
]

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\bigtrap.py", "w", encoding="utf-8").write(s)
print("вариантов:", s.count('("B_'))
