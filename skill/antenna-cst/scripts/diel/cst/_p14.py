# -*- coding: utf-8 -*-
"""v5: бобышка порта 26x18 (без тонкой полости вокруг стыка), торцы пластины плоские (relief = 0)."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\stand5.py")
s = p.read_text(encoding="utf-8")
rep = [
    ('setp("relief", 0.08, "занижение торца пластины вне пояска")',
     'setp("relief", 0.0, "занижения нет: торцы пластины плоские (CST: полость занижения резонирует)")\n'
     'setp("bx", 13.0, "бобышка порта: полуширина по x (26)")\nsetp("by", 9.0, "бобышка порта: полувысота по y (18)")'),
    ('    for e, (za, zb) in enumerate((("0", "relief"), ("%s-relief" % L, L)), 1):\n        t = "rel%d_%s" % (e, name)',
     '    for e, (za, zb) in enumerate((("0", "relief"), ("%s-relief" % L, L)), 1):\n        if P_RELIEF() <= 0:\n            break\n        t = "rel%d_%s" % (e, name)'),
    ('    H(name + " бобышка", octagon(name, comp, ALSI, 0, 0, zb[0], "Lb"))',
     '    H(name + " бобышка", brick(name, comp, ALSI, ("-bx", "bx"), ("-by", "by"), zb))'),
]
for a, b in rep:
    assert a in s, a[:60]
    s = s.replace(a, b)
s = s.replace("def plate5(H, comp, name, L, channel=True):",
              "def P_RELIEF():\n    return float(dict((n, v) for n, v, _ in s2.PAR)['relief'])\n\n\ndef plate5(H, comp, name, L, channel=True):")
p.write_text(s, encoding="utf-8")

q = Path(r"C:\WORK\diel\cst\drawings5.py")
t = q.read_text(encoding="utf-8")
rep = [
    ('"Пояски (кольцо 19×11 вокруг канала): плоскостность 0,002, параллельность торцов 0,003, Ra 0,2."',
     '"Торцы: в зоне контакта 26×18 плоскостность 0,002, параллельность 0,003, Ra 0,2 (шлифование/PCD)."'),
    ('"Вне поясков занижение 0,02±0,01 (см. разрез); на поясках и в канале - без покрытий."',
     '"Торцы плоские, без занижений и покрытий; в зоне 26×18 - без рисок и забоин."'),
    ('    v.rect(-a / 2 - lw, -b / 2 - lw, a / 2 + lw, b / 2 + lw, dl.LW_THIN)\n    v.circle(-rx',
     '    v.rect(-13, -9, 13, 9, dl.LW_THIN)\n    v.circle(-rx'),
    ('    v.dim((-a / 2 - lw, -b / 2 - lw), (a / 2 + lw, -b / 2 - lw), -14, "поясок 19×11")',
     '    v.dim((-13, -9), (13, -9), -14, "зона контакта 26×18")'),
    ('    w.leader((0, b / 2 + lw + 2), (318, 214), "вне пояска −0,02")\n', ''),
    ('    v.poly(octagon_pts(), dl.LW_THIN)', '    v.rect(-13, -9, 13, 9, dl.LW_THIN)'),
    ('    v.dim((-W / 2, -W / 2), (W / 2, -W / 2), -14, "□35")', '    v.dim((-13, -9), (13, -9), -24, "26×18 (бобышка)")'),
    ('    w.rect(min(zb0, zb1), -W / 2, max(zb0, zb1), -b / 2, hatch="////")\n    w.rect(min(zb0, zb1), b / 2, max(zb0, zb1), W / 2, hatch="////")',
     '    w.rect(min(zb0, zb1), -9, max(zb0, zb1), -b / 2, hatch="////")\n    w.rect(min(zb0, zb1), b / 2, max(zb0, zb1), 9, hatch="////")'),
    ('    w.dim((min(zb0, zb1), -W / 2), (max(zb0, zb1), -W / 2), -8, "8")', '    w.dim((min(zb0, zb1), -9), (max(zb0, zb1), -9), -8, "8")'),
    ('    sh.text(w.p(fa, W / 2 + 6)[0], w.p(fa, W / 2 + 6)[1], "А", size=1.3)', '    sh.text(w.p(fa, 15)[0], w.p(fa, 15)[1], "А", size=1.3)'),
    ('"Торец А (бобышка): плоскостность 0,002, Ra 0,2; без покрытий."', '"Торец А (бобышка 26×18): плоскостность 0,002, Ra 0,2; без покрытий и рисок."'),
]
for a, b_ in rep:
    assert a in t, a[:70]
    t = t.replace(a, b_)
q.write_text(t, encoding="utf-8")
print("ok")
