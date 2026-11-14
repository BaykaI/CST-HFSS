# -*- coding: utf-8 -*-
"""Вместо перегородки — эллиптический участок волновода у порта (sp["ellip"] = [длина, мм; радиус по y, мм]): металлическая
«подкладка» = цилиндр R0 минус эллиптический цилиндр (R0 по x, Ry по y). Две моды TE11 получают разные частоты среза, низшая —
с E ∥ y; порт однозначно возбуждает её при любой сетке. Адаптивное уточнение сетки портов — по умолчанию (включено)."""
import re

for p in ("gen.py", "gen_ports.py"):
    s = open(p, encoding="utf-8").read()
    i0 = s.find('if sp.get("septum"):')
    i1 = s.find('H.append(("metal", s))')
    if i0 >= 0:
        s = s[:i0] + s[i1:]
    s = s.replace('H.append(("portmesh", \'Solver.AdaptivePortMeshing "False"\'))\n', "")
    if 'sp.get("ellip")' not in s:
        s = s.replace('H.append(("metal", s))', '''if sp.get("ellip"):                                                                         # эллиптический участок у порта
    Le, Rye = sp["ellip"]
    R0e = G[0][0]
    for i, (x, y, a, *_) in enumerate(LAY, 1):
        s += cyl("el%d" % i, "metal", "PEC", R0e, 0, zF, zF + Le, x, y)
        s += ('With ECylinder\\n.Reset\\n.Name "ei%d"\\n.Component "metal"\\n.Material "PEC"\\n.Xradius "%g"\\n.Yradius "%g"\\n.Axis "z"\\n'
              '.Zrange "%g", "%g"\\n.Xcenter "%g"\\n.Ycenter "%g"\\n.Segments "0"\\n.Create\\nEnd With\\n') % (i, R0e, Rye, zF, zF + Le, x, y)
        s += 'Solid.Subtract "metal:el%d", "metal:ei%d"\\n' % (i, i)
H.append(("metal", s))''', 1)
    open(p, "w", encoding="utf-8").write(s)
    print(p, "septum:", s.count("septum"), "ellip:", s.count("ellip"), "portmesh:", s.count("AdaptivePortMeshing"))
