# -*- coding: utf-8 -*-
"""Опоры вала: Ø12 под втулку не помещается в опору 14 (низ порта 2 над ней) -> вал прямо в Ø8H8 печатной опоры."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\drawings5.py")
s = p.read_text(encoding="utf-8")
R = [
    ('    V += 2 * (8 * 14 * 14 - math.pi * 6 ** 2 * 8)', '    V += 2 * (8 * 14 * 14 - math.pi * 4 ** 2 * 8)'),
    ('    m.circle(cz, cy, 6)\n    m.cross(cz, cy, 6)\n', '    m.circle(cz, cy, 4)\n    m.cross(cz, cy, 4)\n'),
    ('    d.circle(cz, cy, 6)\n    d.cross(cz, cy, 6, 2.0)\n', '    d.circle(cz, cy, 4)\n    d.cross(cz, cy, 4, 2.0)\n'),
    ('sh.leader(d.p(cz + 6 * math.cos(t_), cy + 6 * math.sin(t_)), pos, "2 отв. Ø12H7")',
     'sh.leader(d.p(cz + 4 * math.cos(t_), cy + 4 * math.sin(t_)), pos, "2 отв. Ø8H8")'),
    ('E.rough(sh, (d.X(cz) + 24, d.Y(cy)), "Ra 1,6", tip=d.p(cz + 6 * math.cos(t_), cy + 6 * math.sin(t_)))',
     'E.rough(sh, (d.X(cz) + 24, d.Y(cy)), "Ra 1,6", tip=d.p(cz + 4 * math.cos(t_), cy + 4 * math.sin(t_)))'),
    ('''    for s_ in (-1, 1):                                              # отверстия Ø12H7 в опорах (невидимые)
        t.hidden((cz - 6, s_ * 9), (cz - 6, s_ * 17))
        t.hidden((cz + 6, s_ * 9), (cz + 6, s_ * 17))''',
     '''    for s_ in (-1, 1):                                              # отверстия Ø8H8 в опорах (невидимые)
        t.hidden((cz - 4, s_ * 9), (cz - 4, s_ * 17))
        t.hidden((cz + 4, s_ * 9), (cz + 4, s_ * 17))'''),
    ('label(sh, t.X(z_) + (-5 if i in (9, 11) else 5), t.Y(x_), str(i))', 'label(sh, t.X(z_) + (-5 if i == 9 else 5), t.Y(x_), str(i))'),
    ('''             "Отверстия Ø5H7 (штифты) и Ø12H7 (опоры) печатать Ø4,8 и Ø11,8, развернуть; Ø5H7 - совместно с портом 1 "
             "(МГТУ.468561.173). В опоры запрессовать втулки 8×12×8 из спечённой бронзы.",''',
     '''             "Отверстия Ø5H7 (штифты) и Ø8H8 (опоры вала) печатать Ø4,8 и Ø7,8, развернуть; Ø5H7 - совместно с портом 1 "
             "(МГТУ.468561.173). Вал вращается прямо в опорах, со смазкой.",'''),
    ('вал Ø8h6 - в бронзовых втулках опор основания МГТУ.741124.175.', 'вал Ø8h6 - в отверстиях Ø8H8 опор основания МГТУ.741124.175 (со смазкой).'),
]
for o, n in R:
    assert o in s, o[:70]
    s = s.replace(o, n)
p.write_text(s, encoding="utf-8")

q = Path(r"C:\WORK\diel\cst\plastic5.py")
t = q.read_text(encoding="utf-8")
o = '        b = b.cut(cyl(6.0, "x", x0, x1, cy, cz))                          # Ø12 под втулку 8×12×8'
assert o in t
t = t.replace(o, '        b = b.cut(cyl(3.9, "x", x0, x1, cy, cz))                          # Ø7,8 -> развернуть Ø8H8 (вал прямо в опоре)')
q.write_text(t, encoding="utf-8")
print("ok")
