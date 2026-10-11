# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\fb.py", encoding="utf-8").read()
s = s.replace(r"cst_run\fb", r"cst_run\ar").replace('"f5%d.cst" % wid', '"a7%d.cst" % wid')
start = s.index("# Согласование геометрией"); end = s.index("for f in ci.running_design_environments():")
new = '''# Скос 8 мм слил второй и третий резонансы: верхняя полоса КСВН<2 стала
# 1536-2006 (470 МГц), КСВН 1,95 - закрыта с запасом. Теперь узкое место -
# нижняя: центр 794 вместо 892, надо поднять на ~100 МГц (+12%). Рычаг - плечи:
# короче плечо, выше частота. Заодно проверяю, тянет ли скос дальше (10, 12).
B = dict(FULL); B["bev"] = 8.0
CASES = [("A_ref8", dict(B))]
for la in (24.0, 26.0, 27.0, 28.0):
    d = dict(B); d["L_a"] = la; CASES.append(("A_la%.0f" % la, d))
for ha in (20.0, 22.0, 24.0):
    d = dict(B); d["H_a"] = ha; CASES.append(("A_ha%.0f" % ha, d))
for la, ha in ((26.0, 22.0), (24.0, 22.0), (26.0, 24.0), (24.0, 20.0)):
    d = dict(B); d["L_a"] = la; d["H_a"] = ha
    CASES.append(("A_la%.0f_ha%.0f" % (la, ha), d))
for bv in (10.0, 12.0):
    d = dict(B); d["bev"] = bv; CASES.append(("A_bv%.0f" % bv, d))
    d2 = dict(B); d2["bev"] = bv; d2["L_a"] = 26.0; d2["H_a"] = 22.0
    CASES.append(("A_bv%.0f_la26_ha22" % bv, d2))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\ar.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(open(r"C:\WORK\antenna_check\ar.py", encoding="utf-8").read())
print("готово, вариантов: 16")
