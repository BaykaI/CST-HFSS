# -*- coding: utf-8 -*-
"""Отключить адаптивное уточнение сетки портов (порты вне узлов сетки CST в треугольной сетке)."""
p = "gen_ports.py"
s = open(p, encoding="utf-8").read()
a = 'H.append(("mesh", '
assert a in s
if "AdaptivePortMeshing" not in s:
    s = s.replace(a, 'H.append(("portmesh", \'Solver.AdaptivePortMeshing "False"\'))\n' + a, 1)
open(p, "w", encoding="utf-8").write(s)
print("ok", s.count("AdaptivePortMeshing"))
