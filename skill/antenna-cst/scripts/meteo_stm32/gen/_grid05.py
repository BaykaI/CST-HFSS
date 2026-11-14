import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
r = open('router.py', encoding='utf-8').read()
r = r.replace('"""Простой трассировщик по сетке для двухслойной платы (A*, шаг 0,635 мм).',
              '"""Простой трассировщик по сетке для двухслойной платы (A*, шаг 0,5 мм, узлы со смещением 0,25 мм —\nна них ложатся выводы LQFP/QFN с шагом 0,5).')
r = r.replace("G = 0.635            # шаг сетки, мм\n",
              "G = 0.5              # шаг сетки, мм\nO = 0.25             # смещение узлов: x = O + ix * G\n\n\ndef gx(i):\n    return O + i * G\n\n\ndef gi(x):\n    return int(round((x - O) / G))\n")
r = r.replace("        self.nx = int(w / G) + 1\n        self.ny = int(h / G) + 1",
              "        self.nx = int((w - O) / G) + 1\n        self.ny = int((h - O) / G) + 1")
r = r.replace("                x, y = ix * G, iy * G", "                x, y = gx(ix), gx(iy)")
r = r.replace("        return int(round(x / G)), int(round(y / G))", "        return gi(x), gi(y)")
r = r.replace("        ix1 = max(0, int((x1 - m) / G)); ix2 = min(self.nx - 1, int((x2 + m) / G) + 1)\n        iy1 = max(0, int((y1 - m) / G)); iy2 = min(self.ny - 1, int((y2 + m) / G) + 1)",
              "        ix1 = max(0, int((x1 - m - O) / G)); ix2 = min(self.nx - 1, int((x2 + m - O) / G) + 1)\n        iy1 = max(0, int((y1 - m - O) / G)); iy2 = min(self.ny - 1, int((y2 + m - O) / G) + 1)")
r = r.replace("            cx = ix * G\n", "            cx = gx(ix)\n").replace("                cy = iy * G\n", "                cy = gx(iy)\n")
r = r.replace("self.vias.append((ax * G, ay * G, netid))", "self.vias.append((gx(ax), gx(ay), netid))")
r = r.replace("self.tracks.append((ax * G, ay * G, ex * G, ey * G, aL, netid, width))",
              "self.tracks.append((gx(ax), gx(ay), gx(ex), gx(ey), aL, netid, width))")
old = """                        if self.via_cnt is not None:
                            self.via_cnt[j] += 1
"""
new = """                        if self.via_cnt is not None:
                            self.via_cnt[j] += 1
                        if dx or dy:            # шаг 0,5 < 0,3 + 0,125 + 0,2: соседние узлы — переходному
                            for LL in (0, 1):
                                if g.occ[LL][j] == 0:
                                    g.occ[LL][j] = netid
                                    self.net_cells.setdefault(netid, set()).add((jx, jy, LL))
"""
assert old in r
r = r.replace(old, new)
r = r.replace("    ix1 = max(0, int(xa / G)); ix2 = min(grid.nx - 1, int(xb / G) + 1)\n    for ix in range(ix1, ix2 + 1):\n        if xa - 0.01 <= ix * G <= xb + 0.01:",
              "    ix1 = max(0, gi(xa) - 1); ix2 = min(grid.nx - 1, gi(xb) + 1)\n    for ix in range(ix1, ix2 + 1):\n        if xa - 0.01 <= gx(ix) <= xb + 0.01:")
r = r.replace("                if y1 is not None and not (y1 <= iy * G <= y2):", "                if y1 is not None and not (y1 <= gx(iy) <= y2):")
open('router.py', 'w', encoding='utf-8').write(r)

m = open('make_board.py', encoding='utf-8').read()
R = [
    ("from router import Grid, Router, G as GS        # noqa: E402", "from router import Grid, Router, G as GS, gx, gi  # noqa: E402"),
    ("    return round(x / GS) * GS, round(y / GS) * GS", "    return gx(gi(x)), gx(gi(y))"),
    ("ESC.setdefault(netname, []).append((int(round(gx / GS)), int(round(gy / GS)), 0 if layer == F else 1))",
     "ESC.setdefault(netname, []).append((gi(gx_), gi(gy_), 0 if layer == F else 1))"),
    ("""    gx, gy = snap(x, y)
    dx, dy = gx - x, gy - y
    if abs(dx) > 1e-3 or abs(dy) > 1e-3:
        if abs(dx) >= abs(dy):
            mid = (gx - math.copysign(abs(dy), dx), y)
        else:
            mid = (x, gy - math.copysign(abs(dx), dy))
        track([(x, y), mid, (gx, gy)], netname, 0.2, layer)""",
     """    gx_, gy_ = snap(x, y)
    dx, dy = gx_ - x, gy_ - y
    if abs(dx) > 1e-3 or abs(dy) > 1e-3:
        if abs(dx) >= abs(dy):
            mid = (gx_ - math.copysign(abs(dy), dx), y)
        else:
            mid = (x, gy_ - math.copysign(abs(dx), dy))
        track([(x, y), mid, (gx_, gy_)], netname, 0.2, layer)"""),
    ("""    for ix in range(int(math.ceil((x1 + shrink) / GS)), int(math.floor((x2 - shrink) / GS)) + 1):
        for iy in range(int(math.ceil((y1 + shrink) / GS)), int(math.floor((y2 - shrink) / GS)) + 1):""",
     """    for ix in range(int(math.ceil((x1 + shrink - 0.25) / GS)), int(math.floor((x2 - shrink - 0.25) / GS)) + 1):
        for iy in range(int(math.ceil((y1 + shrink - 0.25) / GS)), int(math.floor((y2 - shrink - 0.25) / GS)) + 1):"""),
    ("cells.sort(key=lambda c: (c[0] * GS - cx) ** 2 + (c[1] * GS - cy) ** 2)", "cells.sort(key=lambda c: (gx(c[0]) - cx) ** 2 + (gx(c[1]) - cy) ** 2)"),
    ("""                ix = int(round(ex / GS))
                if (ix * GS - ex) * dx < 0:
                    ix += dx
                iy = int(round(py / GS))""", """                ix = gi(ex)
                if (gx(ix) - ex) * dx < 0:
                    ix += dx
                iy = gi(py)"""),
    ("""                iy = int(round(ey / GS))
                if (iy * GS - ey) * dy < 0:
                    iy += dy
                ix = int(round(px / GS))""", """                iy = gi(ey)
                if (gx(iy) - ey) * dy < 0:
                    iy += dy
                ix = gi(px)"""),
    ("stubs.append((px, py, ix * GS, iy * GS, ls[0], nm, min(w, 0.25)))", "stubs.append((px, py, gx(ix), gx(iy), ls[0], nm, min(w, 0.25)))"),
    ("grid.block_rect(min(px, ix * GS), min(py, iy * GS), max(px, ix * GS), max(py, iy * GS), (ls[0],), jid(jn),",
     "grid.block_rect(min(px, gx(ix)), min(py, gx(iy)), max(px, gx(ix)), max(py, gx(iy)), (ls[0],), jid(jn),"),
    ("    ix, iy = int(round(x2 / GS)), int(round(y2 / GS))", "    ix, iy = gi(x2), gi(y2)"),
    ("print('   терм (%.2f, %.2f) L%s' % (ix * GS, iy * GS, L), nb)", "print('   терм (%.2f, %.2f) L%s' % (gx(ix), gx(iy), L), nb)"),
    ("'узел (%.2f, %.2f) слой %s' % (ix * GS, iy * GS, 'F' if L == 0 else 'B'))", "'узел (%.2f, %.2f) слой %s' % (gx(ix), gx(iy), 'F' if L == 0 else 'B'))"),
    ("            ext = (0.55 + 0.62 * lvl) if big else (0.25 + 0.4 * lvl)", "            ext = (0.3 + 0.5 * lvl) if big else (0.25 + 0.4 * lvl)"),
    ("        for lvl in ((num % 3, (num + 1) % 3, (num + 2) % 3) if big else (0, 1, 2, 3)):", "        for lvl in (0, 1, 2, 3):"),
    ("""POWER_W = {'+3V3': 0.4, '+5V': 0.4, '+3V3_SENS': 0.4, 'AUX_3V3': 0.4, 'AUX_5V': 0.4, 'USB_VBUS': 0.4,
           'SYS_RAW': 0.3, 'BAT_PROT': 0.3, 'Net-(FU5-Pad1)': 0.4}     # 0,4 — проходит по сетке 0,635 без «толстого» режима""",
     """POWER_W = {'+3V3': 0.3, '+5V': 0.3, '+3V3_SENS': 0.3, 'AUX_3V3': 0.3, 'AUX_5V': 0.3, 'USB_VBUS': 0.3,
           'SYS_RAW': 0.3, 'BAT_PROT': 0.3, 'Net-(FU5-Pad1)': 0.3}     # ветви питания (токи <= 0,5 А); 0,3 — по сетке 0,5"""),
]
for a, b in R:
    assert a in m, a[:60]
    m = m.replace(a, b)
open('make_board.py', 'w', encoding='utf-8').write(m)
print('left GS uses:', [l.strip() for l in m.split('\n') if 'GS' in l and 'import' not in l])
