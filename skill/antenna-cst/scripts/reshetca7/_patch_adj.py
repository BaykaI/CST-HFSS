# -*- coding: utf-8 -*-
for p in ("gen.py", "gen_ports.py"):
    s = open(p, encoding="utf-8").read()
    a = ".AdjustPolarization \"True\"\n.PolarizationAngle \"90.0\"\n'"
    assert a in s, p
    s = s.replace(a, ".AdjustPolarization \"%s\"\n.PolarizationAngle \"90.0\"\n'", 1)
    b = "% (i, x - R0, x + R0, y - R0, y + R0, zF, zF)"
    assert b in s, p
    s = s.replace(b, '% (i, "False" if sp.get("ellip") else "True", x - R0, x + R0, y - R0, y + R0, zF, zF)   # с эллипсом мода однозначна', 1)
    open(p, "w", encoding="utf-8").write(s)
    print(p, "ok")
