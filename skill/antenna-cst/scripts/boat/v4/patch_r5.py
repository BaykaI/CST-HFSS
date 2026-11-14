# -*- coding: utf-8 -*-
"""Пятый круг: SWD без пересечений (SWDIO сверху, SWCLK снизу), без C17, сдвиги по дворикам, земля датчика."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

# --- SWDIO: via → B x=20.3 вверх → y=3.9 → J3.2; от J3.2 сверху y=2.9 → x=32.8 → J2.2
rep('track([(m[3][0] + 1.0, m[3][1]), (VX, m[3][1])], "SWDIO"); via(VX, m[3][1], "SWDIO")\n'
    'track([(VX, m[3][1]), (23.6, m[3][1]), (23.6, 4.6), (J3P[3][0], 4.6), J3P[3]], "SWDIO", layer=B)\n'
    'track([(J3P[3][0], 4.6), (32.0, 4.6), (32.0, J2P[2][1]), (32.8, J2P[2][1])], "SWDIO", layer=B); via(32.8, J2P[2][1], "SWDIO")\n'
    'track([(32.8, J2P[2][1]), (J2P[2][0] + 1.0, J2P[2][1])], "SWDIO")',
    'track([(m[3][0] + 1.0, m[3][1]), (VX, m[3][1])], "SWDIO"); via(VX, m[3][1], "SWDIO")\n'
    'track([(VX, m[3][1]), (20.3, m[3][1]), (20.3, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWDIO", layer=B)\n'
    'track([J3P[2], (J3P[2][0], 2.9), (32.8, 2.9), (32.8, J2P[2][1]), (J2P[2][0] + 1.0, J2P[2][1])], "SWDIO")')
# --- SWCLK: via → B x=23.6 → y=5.3 → x=33.6 → via → J2.4; ответвление по B вниз в J3.3
rep('track([(m[4][0] + 1.0, m[4][1]), (VX, m[4][1])], "SWCLK"); via(VX, m[4][1], "SWCLK")\n'
    'track([(VX, m[4][1]), (22.6, m[4][1]), (22.6, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWCLK", layer=B)\n'
    'track([(J3P[2][0], 3.9), (33.4, 3.9), (33.4, J2P[4][1])], "SWCLK", layer=B); via(33.4, J2P[4][1], "SWCLK")\n'
    'track([(33.4, J2P[4][1]), (J2P[4][0] + 1.0, J2P[4][1])], "SWCLK")',
    'track([(m[4][0] + 1.0, m[4][1]), (VX, m[4][1])], "SWCLK"); via(VX, m[4][1], "SWCLK")\n'
    'track([(VX, m[4][1]), (23.6, m[4][1]), (23.6, 5.3), (33.6, 5.3), (33.6, J2P[4][1])], "SWCLK", layer=B); via(33.6, J2P[4][1], "SWCLK")\n'
    'track([(J3P[3][0], 5.3), J3P[3]], "SWCLK", layer=B)\n'
    'track([(33.6, J2P[4][1]), (J2P[4][0] + 1.0, J2P[4][1])], "SWCLK")')
rep('J3, J3P = header("J3", 20.5, HY, ["NRST", "SWCLK", "SWDIO", "GND", "3V3"], value="SWD 1x5")',
    'J3, J3P = header("J3", 20.5, HY, ["NRST", "SWDIO", "SWCLK", "GND", "3V3"], value="SWD 1x5")')
# --- 3V3: J2.1 сверху по y=4.3; J3.5 по B от магистрали x=36.0 через y=0.9
rep('track([(21.8, 7.6), (21.8, 4.3), (J3P[5][0], 4.3), J3P[5]], "3V3", TRK)\n'
    'track([(J2P[1][0], 4.3), J2P[1]], "3V3", TRK)',
    'track([(21.8, 7.6), (21.8, 4.3), (J2P[1][0], 4.3), J2P[1]], "3V3", TRK)\n'
    'track([(36.0, ADUM_ROWS["U2"] - 2.825), (36.0, 0.9), (J3P[5][0], 0.9), J3P[5]], "3V3", TRK, B)')
# --- ADuM конденсаторы дальше от корпуса (row-3.6), via на уровне нижней площадки
rep('    CAPS1[ref] = c0603("C1%d" % (i + 1), 36.3, y - 3.3, "GND", "3V3", 90, "100n")',
    '    CAPS1[ref] = c0603("C1%d" % (i + 1), 36.3, y - 3.6, "GND", "3V3", 90, "100n")')
rep('    CAPS2[ref] = c0603("C1%d" % (i + 4), 43.7, y - 3.3, "GND_ISO", "3V3_ISO", 90, "100n")',
    '    CAPS2[ref] = c0603("C1%d" % (i + 4), 43.7, y - 3.6, "GND_ISO", "3V3_ISO", 90, "100n")')
rep('track([(padpos(Q2, 2)[0], 38.6), (35.0, 38.6), (35.0, 29.0), (36.0, 29.0), (36.0, ADUM_ROWS["U2"] - 2.525)], "3V3", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    yv = 22.6 if ref == "U4" else y - 2.525',
    'track([(padpos(Q2, 2)[0], 38.6), (35.0, 38.6), (35.0, 29.0), (36.0, 29.0), (36.0, ADUM_ROWS["U2"] - 2.825)], "3V3", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    yv = 22.6 if ref == "U4" else y - 2.825')
rep('track([(45.0, 5.4), (44.6, 5.4), (44.6, ADUM_ROWS["U3"] - 2.525)], "3V3_ISO", TRK, B)\n'
    'track([(VI, 21.5), (44.6, 21.5)], "3V3_ISO", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    yv = 21.5 if ref == "U4" else y - 2.525',
    'track([(45.0, 5.4), (44.6, 5.4), (44.6, ADUM_ROWS["U3"] - 2.825)], "3V3_ISO", TRK, B)\n'
    'track([(VI, 21.5), (44.6, 21.5)], "3V3_ISO", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    yv = 21.5 if ref == "U4" else y - 2.825')
rep('for ref, vy in [("U2", 4.1), ("U3", 11.1), ("U4", 19.7)]:\n    vx = 43.3 if ref == "U4" else 43.7',
    'for ref, vy in [("U2", 3.8), ("U3", 10.8), ("U4", 19.4)]:\n    vx = 43.3 if ref == "U4" else 43.7')
# --- без C17: VDD_IO (pad1) питается от магистрали через via (47.0,14.9)
rep('C17 = c0603("C17", 47.4, 11.2, "3V3_ISO", "GND_ISO", 90, "100n")\nif padpos(C17, 1)[1] < padpos(C17, 2)[1]:\n    C17.SetOrientationDegrees(270)\n', '')
rep('via(47.4, 9.8, "3V3_ISO"); track([(VI, 9.8), (47.4, 9.8)], "3V3_ISO", TRK, B)\n'
    'track([(47.4, 9.8), (46.5, 9.8), (46.5, padpos(C17, 1)[1]), padpos(C17, 1)], "3V3_ISO", TRK)\n'
    'track([padpos(C17, 1), (47.4, LP[1][1]), LP[1]], "3V3_ISO", TRK)',
    'via(47.0, 14.9, "3V3_ISO"); track([(VI, 14.9), (47.0, 14.9)], "3V3_ISO", TRK, B)\n'
    'track([(47.0, 14.9), (47.0, LP[1][1]), LP[1]], "3V3_ISO", TRK)')
# INT1_I по B на y=15.4; земля площадки 10 через (52.6,16.6)
rep('track([(43.9, AP["U3"][7][1]), (43.9, 14.75), (53.3, 14.75)], "INT1_I", TRK, B); via(53.3, 14.75, "INT1_I")\n'
    'track([(53.3, 14.75), LP[11]], "INT1_I", TRK)',
    'track([(43.9, AP["U3"][7][1]), (43.9, 15.4), (53.3, 15.4)], "INT1_I", TRK, B); via(53.3, 15.4, "INT1_I")\n'
    'track([(53.3, 15.4), (53.3, LP[11][1]), LP[11]], "INT1_I", TRK)')
rep('track([LP[10], (52.2, LP[10][1]), (52.2, 16.0)], "GND_ISO", TRK); via(52.2, 16.0, "GND_ISO")',
    'track([LP[10], (52.6, LP[10][1]), (52.6, 16.6)], "GND_ISO", TRK); via(52.6, 16.6, "GND_ISO")')
# C10 ближе к C9, земля C9 через переходное
rep('C10 = c0603("C10", 54.4, 11.3, "3V3_ISO", "GND_ISO", 0, "1u")',
    'C10 = c0603("C10", 53.6, 11.3, "3V3_ISO", "GND_ISO", 0, "1u")\ntrack([padpos(C9, 2), (padpos(C9, 2)[0], 10.1)], "GND_ISO", TRK); via(padpos(C9, 2)[0], 10.1, "GND_ISO")')
# --- сдвиги по дворикам
rep('R3 = r0603("R3", 30.5, 35.05, "3V3", "ISO_EN", 0, "100k")', 'R3 = r0603("R3", 29.5, 35.05, "3V3", "ISO_EN", 0, "100k")')
rep('C1 = c0805("C1", 19.5, 43.2, "VBAT", "GND", 0, "10u")', 'C1 = c0805("C1", 18.6, 43.3, "VBAT", "GND", 0, "10u")')
rep('C7 = c0603("C7", 45.5, 39.3, "5V_ISO", "GND_ISO", 0, "1u")', 'C7 = c0603("C7", 46.0, 39.3, "5V_ISO", "GND_ISO", 0, "1u")')
rep('Q4 = sot23("Q4", 26.4, 33.5, "BUZ_B", "GND", "BUZ_C", 0, "MMBT2222")', 'Q4 = sot23("Q4", 26.8, 33.5, "BUZ_B", "GND", "BUZ_C", 0, "MMBT2222")')
# --- лишнее сшивающее переходное у модуля
rep('(28.0, 44.6), (36.5, 44.6), (18.0, 7.6)]', '(28.0, 44.6), (36.5, 44.6)]')
io.open(p, 'w', encoding='utf-8').write(s)
print('patched r5')
