# -*- coding: utf-8 -*-
NEW = r'''elif mode == "plate_tubes":                                                               # пластина + трубки под ней
    tP = sp.get("plate_t", 2.0)
    if "plate_size" in sp:
        sx, sy = sp["plate_size"]
        x0, x1, y0, y1 = -sx / 2, sx / 2, -sy / 2, sy / 2
    else:
        m = sp.get("plate_margin", 3.0)
        xs, ys = [p[0] for p in LAY], [p[1] for p in LAY]
        rT = G[-1][0] + WALL
        x0, x1, y0, y1 = min(xs) - rT - m, max(xs) + rT + m, min(ys) - rT - m, max(ys) + rT + m
    s += ('With Brick\n.Reset\n.Name "plate"\n.Component "metal"\n.Material "PEC"\n.Xrange "%g", "%g"\n.Yrange "%g", "%g"\n'
          '.Zrange "%g", "0"\n.Create\nEnd With\n') % (x0, x1, y0, y1, -tP)
    for i, (x, y, a, *_) in enumerate(LAY, 1):
        R = G[-1][0]
        s += cyl("h%d" % i, "metal", "PEC", R, 0, -tP, 0, x, y) + 'Solid.Subtract "metal:plate", "metal:h%d"\n' % i
        s += cyl("t%d" % i, "metal", "PEC", R + WALL, R, zF, -tP, x, y) + 'Solid.Add "metal:plate", "metal:t%d"\n' % i
'''
A = "else:                                                                                     # плита с отверстиями\n"
for p in ("gen.py", "gen_ports.py"):
    s = open(p, encoding="utf-8").read()
    assert A in s and "plate_tubes" not in s, p
    s = s.replace(A, NEW + A, 1)
    open(p, "w", encoding="utf-8").write(s)
print("ok")
