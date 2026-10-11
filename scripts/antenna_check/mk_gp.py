# -*- coding: utf-8 -*-
s = open(r"C:\WORK\antenna_check\ar.py", encoding="utf-8").read()
s = s.replace(r"cst_run\ar", r"cst_run\gp").replace('"a7%d.cst" % wid', '"g8%d.cst" % wid')
start = s.index("# Скос 8 мм слил"); end = s.index("for f in ci.running_design_environments():")
new = '''# ОШИБКА В ГЕОМЕТРИИ: при L_a >= 19 загибы перекрываются и сливаются в сплошную
# перекладину - "плечи" были замкнутой рамкой 58 x 26. Открываю зазор между
# концами: L_a < 19 даёт зазор 38 - 2*L_a. Это ёмкостная связь концов плеч -
# рычаг частоты нижней полосы, который до сих пор не был задействован.
B = dict(FULL); B["bev"] = 8.0
CASES = []
for la in (8.0, 12.0, 15.0, 17.0):
    d = dict(B); d["L_a"] = la; CASES.append(("G_la%.0f" % la, d))
for la, ha in ((12.0, 30.0), (15.0, 30.0), (12.0, 34.0)):
    d = dict(B); d["L_a"] = la; d["H_a"] = ha
    CASES.append(("G_la%.0f_ha%.0f" % (la, ha), d))
# тот же зазор при скосе 6 - верх там закрыт впритык, низ шире
for la in (12.0, 15.0):
    d = dict(FULL); d["bev"] = 6.0; d["L_a"] = la
    CASES.append(("G6_la%.0f" % la, d))

'''
s = s[:start] + new + s[end:]
open(r"C:\WORK\antenna_check\gp.py", "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("ok, вариантов: 9")
