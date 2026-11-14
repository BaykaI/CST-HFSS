import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
r = open('router.py', encoding='utf-8').read()
old = """            if g.via_ok[i]:
                L2 = 1 - L
                o = g.occ[L2][i]
                if o == 0 or o == netid:"""
new = """            if g.via_ok[i] and self._via_room(ix, iy, netid):
                L2 = 1 - L
                o = g.occ[L2][i]
                if o == 0 or o == netid:"""
assert old in r
r = r.replace(old, new)
old = """    def _fat_free(self, ix, iy, L, netid, is_term):"""
new = """    def _via_room(self, ix, iy, netid):
        \"\"\"переходное (0,6) занимает и соседние узлы: они должны быть свободны или своей цепи на обоих слоях\"\"\"
        g = self.g
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            jx, jy = ix + dx, iy + dy
            if 0 <= jx < g.nx and 0 <= jy < g.ny:
                j = g.idx(jx, jy)
                for L in (0, 1):
                    if g.occ[L][j] not in (0, netid):
                        return False
        return True

    def _fat_free(self, ix, iy, L, netid, is_term):"""
r = r.replace(old, new)
open('router.py', 'w', encoding='utf-8').write(r)

s = open('place.py', encoding='utf-8').read()
for a, b in (("put_local(d['L'], ox, oy, orot, 7.25, 0, 0)", "put_local(d['L'], ox, oy, orot, 7.35, 0, 0)"),
             ("put_local(d['CB'], ox, oy, orot, 2.15, 0.6, 270)", "put_local(d['CB'], ox, oy, orot, 2.25, 0.6, 270)"),
             ("put_local(d['CO1'], ox, oy, orot, 13.2, 2.3, 270)", "put_local(d['CO1'], ox, oy, orot, 13.3, 2.3, 270)"),
             ("put_local(d['CO2'], ox, oy, orot, 16.55, 2.3, 270)", "put_local(d['CO2'], ox, oy, orot, 16.65, 2.3, 270)")):
    assert a in s, a
    s = s.replace(a, b)
open('place.py', 'w', encoding='utf-8').write(s)

m = open('make_board.py', encoding='utf-8').read()
R = [
    ("    lrect(o, sw, 0.45, 0.6, 5.78, 2.1)\n", "    lrect(o, sw, 0.45, 0.6, 5.88, 2.1)\n"),
    ("    ltrack(o, [(0.9, 0.25), (1.75, 0.25), (2.15, -0.15)], bst, 0.25)\n", "    ltrack(o, [(0.9, 0.25), (1.85, 0.25), (2.25, -0.15)], bst, 0.25)\n"),
    ("    ltrack(o, [(0.9, -0.25), (1.05, -0.25), (1.25, -0.45), (1.25, -1.05), (2.0, -1.8)], ss, 0.2)\n",
     "    ltrack(o, [(0.9, -0.25), (1.05, -0.25), (1.4, -0.6), (1.4, -1.1), (1.75, -1.45)], ss, 0.2)\n"
     "    # перешейки от выводов VIN/GND/SW к полигонам — дорожками (заливка в 0,3 мм может не пройти)\n"
     "    ltrack(o, [(-0.9, 0.25), (-1.6, 0.25)], vin, 0.25)\n"
     "    ltrack(o, [(-0.74, 0.75), (-0.74, 1.4)], 'GND', 0.25)\n"
     "    ltrack(o, [(0.9, 0.75), (1.6, 0.75)], sw, 0.25)\n"),
    ("    ut([(s_ * 3.55, -3.4), (s_ * 3.9, -3.75), (s_ * 3.9, -4.4)], 'GND', 0.25)\n    via(ux + s_ * 3.9, uy - 4.4, 'GND')\n",
     "    ut([(s_ * 3.3, -3.2), (s_ * 3.3, -3.9), (s_ * 2.75, -4.45)], 'GND', 0.25)\n    via(ux + s_ * 2.6, uy - 4.6, 'GND')\n"),
]
for a, b in R:
    assert a in m, a[:70]
    m = m.replace(a, b)
# перешейки DA5
m = m.replace("# BOOT1/BOOT2: от вывода 15/14 вверх к конденсатору\n",
              "ltrack(o5, [(-1.0, 1.0), (-1.0, 2.0)], 'SYS_RAW', 0.25)\n"
              "ltrack(o5, [(0.0, 1.0), (0.0, 2.2)], 'GND', 0.25)\n"
              "ltrack(o5, [(1.0, 1.0), (1.0, 2.0)], '+12V_REP', 0.25)\n"
              "ltrack(o5, [(-0.5, -1.0), (-0.5, -3.5)], SW1, 0.25)\n"
              "ltrack(o5, [(0.5, -1.0), (0.5, -3.5)], SW2, 0.25)\n"
              "# BOOT1/BOOT2: от вывода 15/14 вверх к конденсатору\n")
# заливки: прямоугольники одной цепи сливаются в один контур
old = """for k, (nm, x1, y1, x2, y2, pr) in enumerate(POLY):
    zone(rpts(x1, y1, x2, y2), nm, F, pr, '%s_p%d' % (nm, k), full=True)
"""
new = """MERGED = {}
for (nm, x1, y1, x2, y2, pr) in POLY:
    ps = MERGED.setdefault(nm, pcbnew.SHAPE_POLY_SET())
    ps.NewOutline()
    for (x, y) in rpts(x1, y1, x2, y2):
        ps.Append(FromMM(x), FromMM(y))
for nm, ps in MERGED.items():
    ps.Simplify()
    for k in range(ps.OutlineCount()):
        o_ = ps.Outline(k)
        zone([(o_.CPoint(i).x / 1e6, o_.CPoint(i).y / 1e6) for i in range(o_.PointCount())], nm, F, 5, '%s_p%d' % (nm, k), full=True)
"""
assert old in m
m = m.replace(old, new)
# скос углов: не задевать чужие дорожки
old = """            for (l, t, r, b, pn, onf, onb, ref) in ALL_PADS:
                if pn != nm_ and ((layer == F and onf) or (layer == B and onb)):
                    if math.hypot(max(l - qx, 0, qx - r), max(t - qy, 0, qy - b)) < w / 2e6 + 0.21:
                        ok = False"""
new = """            for (l, t, r, b, pn, onf, onb, ref) in ALL_PADS:
                if pn != nm_ and ((layer == F and onf) or (layer == B and onb)):
                    if math.hypot(max(l - qx, 0, qx - r), max(t - qy, 0, qy - b)) < w / 2e6 + 0.21:
                        ok = False
            for (sx1, sy1, sx2, sy2, sw, Lr, sn) in seg_list:
                if sn != nm_ and Lr == layer and seg_dist(qx, qy, sx1, sy1, sx2, sy2) < w / 2e6 + sw / 2 + 0.21:
                    ok = False
            for (vx, vy, vn) in via_list:
                if vn != nm_ and math.hypot(vx - qx, vy - qy) < w / 2e6 + 0.3 + 0.21:
                    ok = False"""
assert old in m
m = m.replace(old, new)
open('make_board.py', 'w', encoding='utf-8').write(m)
print('ok')
