# -*- coding: utf-8 -*-
"""Восьмой круг: островки земли (J3.4, J4.3, участок у J2), зуммер между магистралью и выводом, Q4."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

rep('track([J3P[4], (29.4, 0.9)], "GND", TRK, B); via(29.4, 0.9, "GND")',
    'track([J3P[4], (J3P[4][0], 3.0), (34.6, 3.0), (35.0, 2.6)], "GND", TRK, B); via(35.0, 2.6, "GND")')
rep('track([J4P[3], (19.4, 0.9)], "GND", TRK, B); via(19.4, 0.9, "GND")',
    'track([J4P[3], (J4P[3][0] + 1.0, 1.6), (J4P[3][0] + 1.0, 6.3)], "GND", TRK)')
# зуммер: BUZ по x=24.35, питание вывода 1 по B
rep('track([(m[6][0] + 1.0, m[6][1]), (25.0, m[6][1]), (25.0, padpos(R5, 1)[1]), padpos(R5, 1)], "BUZ")',
    'track([(m[6][0] + 1.0, m[6][1]), (24.35, m[6][1]), (24.35, padpos(R5, 1)[1]), padpos(R5, 1)], "BUZ")')
rep('track([(TX3, BZY), (BZX - 3.8, BZY)], "3V3", PWR)',
    'via(TX3, BZY, "3V3"); track([(TX3, BZY), (BZX - 3.8, BZY)], "3V3", PWR, B)')
rep('Q4 = sot23("Q4", 28.6, 34.6, "BUZ_B", "GND", "BUZ_C", 0, "MMBT2222")', 'Q4 = sot23("Q4", 29.0, 34.6, "BUZ_B", "GND", "BUZ_C", 0, "MMBT2222")')
# земля GND1 U2/U3 — на земляную площадку следующего конденсатора, U4 — переходное
rep('for ref, vy in [("U2", 11.2), ("U3", 19.4), ("U4", 27.8)]:\n'
    '    track([AP[ref][4], (36.9, AP[ref][4][1]), (36.9, vy)], "GND", TRK); via(36.9, vy, "GND")\n'
    '    track([AP[ref][5], (42.3, AP[ref][5][1] + 0.5), (42.3, vy)], "GND_ISO", TRK); via(42.3, vy, "GND_ISO")',
    'for ref, vy in [("U2", 11.2), ("U3", 19.4), ("U4", 27.8)]:\n'
    '    track([AP[ref][5], (42.3, AP[ref][5][1] + 0.5), (42.3, vy)], "GND_ISO", TRK); via(42.3, vy, "GND_ISO")\n'
    'track([AP["U4"][4], (36.9, AP["U4"][4][1]), (36.9, 27.8)], "GND", TRK); via(36.9, 27.8, "GND")\n'
    'track([AP["U2"][4], (36.3, AP["U2"][4][1]), padpos(CAPS1["U3"], 1)], "GND", TRK)\n'
    'track([AP["U3"][4], (36.3, AP["U3"][4][1]), padpos(CAPS1["U4"], 1)], "GND", TRK)')
# дополнительные сшивающие переходные в замкнутых участках
rep('(27.2, 18.4), (34.0, 30.0)', '(27.2, 18.4), (34.0, 30.0), (34.2, 12.6)')
rep('(70.0, 20.0), (56.0, 44.6), (68.0, 36.0)]', '(70.0, 20.0), (56.0, 44.6), (68.0, 36.0), (56.3, 13.3), (53.0, 8.6)]')
io.open(p, 'w', encoding='utf-8').write(s)
print('patched r8')
