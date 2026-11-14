# -*- coding: utf-8 -*-
"""Правки четвёртого круга: SWD к J3 без пересечений, C17, земляные переходные, PS1 без термобарьера."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

# J3: SWCLK на 2, SWDIO на 3
rep('J3, J3P = header("J3", 20.5, HY, ["NRST", "SWDIO", "SWCLK", "GND", "3V3"], value="SWD 1x5")',
    'J3, J3P = header("J3", 20.5, HY, ["NRST", "SWCLK", "SWDIO", "GND", "3V3"], value="SWD 1x5")')
rep('track([(VX, m[3][1]), (23.2, m[3][1]), (23.2, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWDIO", layer=B)\n'
    'track([(J3P[2][0], 3.9), (32.8, 3.9), (32.8, J2P[2][1])], "SWDIO", layer=B); via(32.8, J2P[2][1], "SWDIO")',
    'track([(VX, m[3][1]), (23.6, m[3][1]), (23.6, 4.6), (J3P[3][0], 4.6), J3P[3]], "SWDIO", layer=B)\n'
    'track([(J3P[3][0], 4.6), (32.0, 4.6), (32.0, J2P[2][1]), (32.8, J2P[2][1])], "SWDIO", layer=B); via(32.8, J2P[2][1], "SWDIO")')
rep('track([(VX, m[4][1]), (22.4, m[4][1]), (22.4, 4.6), (J3P[3][0], 4.6), J3P[3]], "SWCLK", layer=B)\n'
    'track([(J3P[3][0], 4.6), (32.0, 4.6), (32.0, J2P[4][1]), (32.8, J2P[4][1])], "SWCLK", layer=B); via(32.8, J2P[4][1], "SWCLK")\n'
    'track([(32.8, J2P[4][1]), (J2P[4][0] + 1.0, J2P[4][1])], "SWCLK")',
    'track([(VX, m[4][1]), (22.6, m[4][1]), (22.6, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWCLK", layer=B)\n'
    'track([(J3P[2][0], 3.9), (33.4, 3.9), (33.4, J2P[4][1])], "SWCLK", layer=B); via(33.4, J2P[4][1], "SWCLK")\n'
    'track([(33.4, J2P[4][1]), (J2P[4][0] + 1.0, J2P[4][1])], "SWCLK")')
# C17: площадка 1 (3V3) снизу, питание заходит сбоку
rep('C17 = c0603("C17", 47.4, 11.2, "3V3_ISO", "GND_ISO", 90, "100n")\nif padpos(C17, 1)[1] > padpos(C17, 2)[1]:\n    C17.SetOrientationDegrees(270)',
    'C17 = c0603("C17", 47.4, 11.2, "3V3_ISO", "GND_ISO", 90, "100n")\nif padpos(C17, 1)[1] < padpos(C17, 2)[1]:\n    C17.SetOrientationDegrees(270)')
rep('track([(47.4, 9.8), padpos(C17, 1)], "3V3_ISO", TRK)\n'
    'track([padpos(C17, 2), (47.4, LP[1][1]), LP[1]], "3V3_ISO", TRK)',
    'track([(47.4, 9.8), (46.5, 9.8), (46.5, padpos(C17, 1)[1]), padpos(C17, 1)], "3V3_ISO", TRK)\n'
    'track([padpos(C17, 1), (47.4, LP[1][1]), LP[1]], "3V3_ISO", TRK)')
# земля конденсаторов ADuM стороны 2 через переходные
rep('# земля ADuM стороны 1 через переходные (полигон до площадок не дотягивается)',
    'for ref, vy in [("U2", 4.1), ("U3", 11.1), ("U4", 19.7)]:\n'
    '    vx = 43.3 if ref == "U4" else 43.7\n'
    '    track([padpos(CAPS2[ref], 1), (vx, padpos(CAPS2[ref], 1)[1]), (vx, vy)], "GND_ISO", TRK); via(vx, vy, "GND_ISO")\n'
    '# земля ADuM стороны 1 через переходные (полигон до площадок не дотягивается)')
# сшивающие переходные земли
rep('# ================================================================ ТРАССИРОВКА, сторона 2',
    'for gx, gy in [(1.0, 1.0), (1.0, 14.0), (1.0, 22.0), (1.0, 33.0), (3.0, 30.0), (9.0, 25.0), (16.0, 24.5), (26.0, 18.4), (34.0, 30.0), (14.0, 44.6), (28.0, 44.6), (36.5, 44.6), (18.0, 7.6)]:\n'
    '    via(gx, gy, "GND")\n'
    'for gx, gy in [(66.0, 12.0), (66.0, 30.0), (45.0, 44.0), (60.0, 6.0), (47.0, 28.0), (52.0, 30.0), (70.0, 20.0), (56.0, 44.6), (68.0, 36.0)]:\n'
    '    via(gx, gy, "GND_ISO")\n'
    '# ================================================================ ТРАССИРОВКА, сторона 2')
io.open(p, 'w', encoding='utf-8').write(s)

p3 = 'v4_body_tail.py'; u = io.open(p3, encoding='utf-8').read()
u = u.replace('for fp in board.GetFootprints():\n    fp.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)',
              'for fp in board.GetFootprints():\n    fp.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_THERMAL)\nPS.SetLocalZoneConnection(pcbnew.ZONE_CONNECTION_NONE)')
io.open(p3, 'w', encoding='utf-8').write(u)
print('patched r4')
