# -*- coding: utf-8 -*-
"""Кулачок v5.2 - С-образный: диск R9 со смещением 5,5 минус отверстие R4 (отверстие выходит за контур на 0,5 мм)."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\drawings5.py")
s = p.read_text(encoding="utf-8")
R = [
    ('''    v = VW(sh, 72, 205, k)
    v.circle(0, -ce, cR)
    v.circle(0, 0, 4.0)
    v.cross(0, 0, 4.0, 2.0)''',
     '''    v = VW(sh, 72, 205, k)
    yi = (cR ** 2 - 16 - ce ** 2) / (2 * ce)                         # точки выхода отверстия на контур
    xi = math.sqrt(16 - yi ** 2)
    a_d = math.degrees(math.atan2(yi + ce, xi))                      # углы на диске (от его центра)
    a_b = math.degrees(math.atan2(yi, xi))                           # углы на отверстии
    pts = [(cR * math.cos(math.radians(t)), -ce + cR * math.sin(math.radians(t))) for t in np.linspace(180 - a_d, 360 + a_d, 160)]
    pts += [(4 * math.cos(math.radians(t)), 4 * math.sin(math.radians(t))) for t in np.linspace(a_b, a_b - 360 + 2 * (90 - a_b), 120)]
    v.poly(pts)
    v.cross(0, 0, 4.0, 2.0)
    v.cross(0, -ce, cR, 2.0)'''),
    ('    dcall(sh, v.p(0, 0), 4 * k, "Ø8H8", ang=60, ext=10)', '    dcall(sh, v.p(0, 0), 4 * k, "Ø8H8", ang=20, ext=12)'),
    ('    E.rough(sh, (30.0, 250.0), "Ra 1,6", tip=v.p(-4 * 0.707, 4 * 0.707))',
     '    E.rough(sh, (30.0, 250.0), "Ra 1,6", tip=v.p(-cR * 0.866, -ce + cR * 0.5))'),
    ('''    notes = ["Контур Ø18 и отверстие Ø8H8 - фрезеровка с ЧПУ в одной установке (допускается ЭЭО); эксцентриситет 5,5±0,05.",''',
     '''    notes = ["Профиль - контур Ø18 и отверстие Ø8H8 в одной установке (ЭЭО или фрезеровка с ЧПУ); эксцентриситет 5,5±0,05; "
             "отверстие выходит за контур (охват вала 285°) - кулачок надевается на вал с торца.",'''),
    ('             "Рабочая поверхность Ø18 - Ra 1,6; допускается закалка 40…45 HRC.",',
     '             "Рабочая поверхность Ø18 - Ra 1,6; допускается закалка 40…45 HRC. Заготовка - плита стальная 8…10.",'),
]
for o, n in R:
    assert o in s, o[:60]
    s = s.replace(o, n)
p.write_text(s, encoding="utf-8")
print("ok")
