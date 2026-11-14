# -*- coding: utf-8 -*-
"""Перегородка в волноводе у порта (sp["septum"] = длина, мм): тонкая PEC-пластина в плоскости y = y0 (вдоль x), от среза порта
вверх. Мода TE11 с E ∥ y её не замечает (касательное E в этой плоскости и так ноль), мода с E ∥ x подавлена — поляризация
порта однозначна при любой сетке (нужно для треугольных и неупорядоченных расстановок)."""
for p in ("gen.py", "gen_ports.py"):
    s = open(p, encoding="utf-8").read()
    a = 'H.append(("metal", s))'
    assert a in s, p
    if "septum" not in s:
        s = s.replace(a, '''if sp.get("septum"):                                                                       # перегородки у портов
    Ls, R0s = sp["septum"], G[0][0]
    for i, (x, y, a, *_) in enumerate(LAY, 1):
        s += ('With Brick\\n.Reset\\n.Name "sep%d"\\n.Component "metal"\\n.Material "PEC"\\n.Xrange "%g", "%g"\\n.Yrange "%g", "%g"\\n'
              '.Zrange "%g", "%g"\\n.Create\\nEnd With\\n') % (i, x - R0s, x + R0s, y - 0.05, y + 0.05, zF, zF + Ls)
''' + a, 1)
    open(p, "w", encoding="utf-8").write(s)
    print(p, s.count("septum"))
