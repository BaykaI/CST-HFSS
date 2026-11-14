# -*- coding: utf-8 -*-
"""Седьмой круг: UART по порядку площадок, J3 правее, магистраль 3V3 на 23,7, зуммер правее, дворики."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

rep('J3, J3P = header("J3", 22.3, HY, ["NRST", "SWDIO", "SWCLK", "GND", "3V3"], value="SWD 1x5")',
    'J3, J3P = header("J3", 23.2, HY, ["NRST", "SWDIO", "SWCLK", "GND", "3V3"], value="SWD 1x5")\n'
    'track([J3P[4], (29.4, 0.9)], "GND", TRK, B); via(29.4, 0.9, "GND")')
rep('J4, J4P = header("J4", 12.3, HY, ["GND", "UART_TX", "UART_RX"], value="UART")\n'
    'track([J4P[1], (13.6, 0.9)], "GND", TRK); via(13.6, 0.9, "GND")',
    'J4, J4P = header("J4", 15.5, HY, ["UART_TX", "UART_RX", "GND"], value="UART")\n'
    'track([J4P[3], (19.4, 0.9)], "GND", TRK, B); via(19.4, 0.9, "GND")')
rep('R6 = r0603("R6", 11.8, 3.3, "LED_A", "LED", 0, "1k")', 'R6 = r0603("R6", 12.1, 3.3, "LED_A", "LED", 0, "1k")')
rep('track([(m[10][0], m[10][1] - 1.0), (m[10][0], 3.7), (J4P[2][0], 3.7), J4P[2]], "UART_TX")\n'
    'track([(m[9][0], m[9][1] - 1.0), (m[9][0], 3.0), (J4P[3][0], 3.0), J4P[3]], "UART_RX")',
    'track([(m[10][0], m[10][1] - 1.0), (m[10][0], 3.5), (J4P[1][0], 3.5), J4P[1]], "UART_TX")\n'
    'track([(m[9][0], m[9][1] - 1.0), (m[9][0], 3.2), (J4P[2][0], 3.2), J4P[2]], "UART_RX")')
rep('TX3 = 23.4                     # магистраль 3V3 сверху', 'TX3 = 23.7                     # магистраль 3V3 сверху')
rep('BZX, BZY = 28.6, 27.5', 'BZX, BZY = 29.4, 27.5')
rep('R5 = r0603("R5", 26.6, 33.65, "BUZ", "BUZ_B", 0, "1k")\nQ4 = sot23("Q4", 30.0, 34.6, "BUZ_B", "GND", "BUZ_C", 0, "MMBT2222")',
    'R5 = r0603("R5", 25.2, 33.65, "BUZ", "BUZ_B", 0, "1k")\nQ4 = sot23("Q4", 28.6, 34.6, "BUZ_B", "GND", "BUZ_C", 0, "MMBT2222")')
rep('track([(m[6][0] + 1.0, m[6][1]), (25.4, m[6][1]), (25.4, padpos(R5, 1)[1]), padpos(R5, 1)], "BUZ")',
    'track([(m[6][0] + 1.0, m[6][1]), (25.0, m[6][1]), (25.0, padpos(R5, 1)[1]), padpos(R5, 1)], "BUZ")')
rep('(26.0, 18.4), (34.0, 30.0)', '(27.2, 18.4), (34.0, 30.0)')
# конденсаторы ADuM дальше от корпусов
rep('    CAPS1[ref] = c0603("C1%d" % (i + 1), 36.3, y - 3.6, "GND", "3V3", 90, "100n")',
    '    CAPS1[ref] = c0603("C1%d" % (i + 1), 36.3, y - 4.1, "GND", "3V3", 90, "100n")')
rep('    CAPS2[ref] = c0603("C1%d" % (i + 4), 43.7, y - 3.6, "GND_ISO", "3V3_ISO", 90, "100n")',
    '    CAPS2[ref] = c0603("C1%d" % (i + 4), 43.7, y - 4.1, "GND_ISO", "3V3_ISO", 90, "100n")')
rep('for ref, (vx, vy) in {"U2": (43.7, 3.3), "U3": (43.7, 11.3), "U4": (42.6, 19.6)}.items():',
    'for ref, (vx, vy) in {"U2": (43.7, 2.6), "U3": (43.0, 11.3), "U4": (42.6, 20.4)}.items():')
rep('    yv = 22.6 if ref == "U4" else y - 2.825\n    via(35.3, yv, "3V3")', '    yv = 22.6 if ref == "U4" else y - 3.325\n    via(35.3, yv, "3V3")')
rep('track([(45.0, 5.4), (44.6, 5.4), (44.6, ADUM_ROWS["U3"] - 2.825)], "3V3_ISO", TRK, B)',
    'track([(45.0, 5.4), (44.6, 5.4), (44.6, ADUM_ROWS["U3"] - 3.325)], "3V3_ISO", TRK, B)')
rep('    yv = 21.5 if ref == "U4" else y - 2.825\n    via(44.6, yv, "3V3_ISO")', '    yv = 21.5 if ref == "U4" else y - 3.325\n    via(44.6, yv, "3V3_ISO")')
rep('C18 = c0603("C18", 56.8, 11.4, "GND_ISO", "ADC_N", 0, "100n")', 'C18 = c0603("C18", 57.0, 11.4, "GND_ISO", "ADC_N", 0, "100n")')
io.open(p, 'w', encoding='utf-8').write(s)

p3 = 'v4_body_tail.py'; u = io.open(p3, encoding='utf-8').read()
u = u.replace('for i, nm in enumerate(["GND", "TX", "RX"]):', 'for i, nm in enumerate(["TX", "RX", "GND"]):')
u = u.replace('for i, nm in enumerate(["3V3", "DIO", "CLK", "GND", "RST"]):', 'for i, nm in enumerate(["RST", "DIO", "CLK", "GND", "3V3"]):')
io.open(p3, 'w', encoding='utf-8').write(u)
print('patched r7')
