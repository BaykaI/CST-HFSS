p = r"C:\WORK\antenna_check\ar.py"
s = open(p, encoding="utf-8").read()
anchor = "for bv in (10.0, 12.0):"
add = '''# скос 6 тоже закрыл верх (1,99; 1709-2006) и низу двигаться меньше (+77 МГц)
B6 = dict(FULL); B6["bev"] = 6.0
CASES.append(("A6_ref", dict(B6)))
for la in (26.0, 27.0, 28.0):
    d = dict(B6); d["L_a"] = la; CASES.append(("A6_la%.0f" % la, d))
for la, ha in ((27.0, 24.0), (26.0, 22.0)):
    d = dict(B6); d["L_a"] = la; d["H_a"] = ha
    CASES.append(("A6_la%.0f_ha%.0f" % (la, ha), d))
'''
s = s.replace(anchor, add + anchor)
open(p, "w", encoding="utf-8").write(s)
import ast; ast.parse(s); print("ok, всего вариантов: 22")
