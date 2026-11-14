# -*- coding: utf-8 -*-
"""plastic5.py -> фрезерованные варианты (резьбы вместо термовставок, без гнезда гайки), вывод в Фрезер, только STEP."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\plastic5.py")
s = p.read_text(encoding="utf-8")
R = [
    ('        b = b.cut(cyl(3.9, "x", x0, x1, cy, cz))                          # Ø7,8 -> развернуть Ø8H8 (вал прямо в опоре)',
     '        b = b.cut(cyl(4.0, "x", x0, x1, cy, cz))                          # Ø8H8 (вал прямо в опоре, смазка)'),
    ('        b = b.cut(cyl(2.4, "y", yb - 12, yb, x, -14))', '        b = b.cut(cyl(2.5, "y", yb - 12, yb, x, -14))'),
    ('    for z in (36, 44):                                                    # слева: вставки М3 (держатель датчиков)\n'
     '        b = b.cut(cyl(2.0, "x", -55, -47, yb - 6, z))',
     '    for z in (36, 44):                                                    # слева: М3 гл. 8 (держатель датчиков)\n'
     '        b = b.cut(cyl(1.25, "x", -55, -47, yb - 6, z))'),
    ('    for z in (-2, 39):                                                    # справа: вставки М4 (кронштейн мотора)\n'
     '        b = b.cut(cyl(2.8, "x", 45, 55, yb - 6, z))',
     '    for z in (-2, 39):                                                    # справа: М4 гл. 10 (кронштейн мотора)\n'
     '        b = b.cut(cyl(1.65, "x", 45, 55, yb - 6, z))'),
    ('    for x in (-40, 40):                                                   # вставки М5 снизу\n'
     '        r = r.cut(cyl(3.2, "y", yb, yb + 10, x, 109))',
     '    for x in (-40, 40):                                                   # М5 гл. 10 снизу\n'
     '        r = r.cut(cyl(2.1, "y", yb, yb + 10, x, 109))'),
    ('    f = f.cut(cyl(1.3, "y", cy, cy + 7, (XH0 + XH1) / 2, cz))             # М3 радиально (самонарез или вставка)\n'
     '    f = f.cut(box((XH0 + XH1) / 2 - 2.9, (XH0 + XH1) / 2 + 2.9, cy + 4.6, cy + 7, cz - 3.0, cz + 3.0))  # гнездо гайки М3\n',
     '    f = f.cut(cyl(1.25, "y", cy, cy + 7, (XH0 + XH1) / 2, cz))            # М3 радиально (установочный винт на вал)\n'),
    ('def export(folder, name, w, rot=None, step=True):', 'def export(folder, name, w, rot=None, step=True, stl=False):'),
    ('    cq.exporters.export(cq.Workplane().add(to_print(s, rot)), str(d / (name + ".stl")), tolerance=0.02,\n'
     '                        angularTolerance=0.1)',
     '    if stl:\n        cq.exporters.export(cq.Workplane().add(to_print(s, rot)), str(d / (name + ".stl")), tolerance=0.02,\n'
     '                            angularTolerance=0.1)'),
    ('    P = "Печать_пластик"', '    P = "Фрезер"'),
    ('''    hb, hl = housing()
    info.append(export(P + "\\\\Корпус_блока_управления", "Корпус", hb, step=True))
    info.append(export(P + "\\\\Корпус_блока_управления", "Крышка", hl, ("x", 180), step=True))
''', '''    hb, hl = housing()                                    # вариант на случай печати; основной - покупной корпус
    info.append(export("Покупка\\\\Корпус_блока_управления_вариант_печать", "Корпус", hb, stl=True))
    info.append(export("Покупка\\\\Корпус_блока_управления_вариант_печать", "Крышка", hl, ("x", 180), stl=True))
'''),
]
for o, n in R:
    assert o in s, o[:70]
    s = s.replace(o, n)
p.write_text(s, encoding="utf-8")
print("ok")
