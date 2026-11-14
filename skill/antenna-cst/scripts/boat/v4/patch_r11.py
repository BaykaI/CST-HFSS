# -*- coding: utf-8 -*-
"""Одиннадцатый круг: MISO/MOSI полностью по B (пять вертикалей 33,0…35,8), конденсаторы ADuM на 35,6,
магистраль 3V3 по B на x=37,3, земля J3.4, SW1 перемычка, сшивающие переходные."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

# конденсаторы стороны 1 левее
rep('    CAPS1[ref] = c0603("C1%d" % (i + 1), 36.3, y - 4.1, "GND", "3V3", 90, "100n")',
    '    CAPS1[ref] = c0603("C1%d" % (i + 1), 35.6, y - 4.1, "GND", "3V3", 90, "100n")')
rep('track([AP["U4"][4], (36.9, AP["U4"][4][1]), (36.9, 27.8)], "GND", TRK); via(36.9, 27.8, "GND")\n'
    'track([AP["U2"][4], (36.3, AP["U2"][4][1]), padpos(CAPS1["U3"], 1)], "GND", TRK)\n'
    'track([AP["U3"][4], (36.3, AP["U3"][4][1]), padpos(CAPS1["U4"], 1)], "GND", TRK)',
    'track([AP["U4"][4], (36.5, AP["U4"][4][1]), (36.5, 28.4)], "GND", TRK); via(36.5, 28.4, "GND")\n'
    'track([AP["U2"][4], (35.6, AP["U2"][4][1]), padpos(CAPS1["U3"], 1)], "GND", TRK)\n'
    'track([AP["U3"][4], (35.6, AP["U3"][4][1]), padpos(CAPS1["U4"], 1)], "GND", TRK)')
# 3V3 по B: x=37,3; via у конденсаторов на 37,3
rep('track([(padpos(Q2, 2)[0], 38.2), (35.0, 38.2), (35.0, 29.0), (35.4, 29.0), (35.4, 0.9), (J3P[5][0], 0.9), J3P[5]], "3V3", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    yv = 22.6 if ref == "U4" else y - 3.325\n'
    '    via(35.4, yv, "3V3")\n'
    '    track([(35.4, yv), (padpos(CAPS1[ref], 2)[0], yv), padpos(CAPS1[ref], 2)], "3V3", TRK)',
    'track([(padpos(Q2, 2)[0], 38.2), (37.3, 38.2), (37.3, 0.9), (J3P[5][0], 0.9), J3P[5]], "3V3", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    yv = y - 3.325\n'
    '    via(37.3, yv, "3V3")\n'
    '    track([(37.3, yv), (padpos(CAPS1[ref], 2)[0], yv), padpos(CAPS1[ref], 2)], "3V3", TRK)')
# MISO/MOSI по B до ADuM
rep('for num, nn, ref, pin, xv, yh in [(24, "SCK", "U2", 3, 33.7, 35.3), (25, "CS", "U3", 3, 34.4, 36.0)]:\n'
    '    track([(m[num][0], m[num][1] + 1.0), (m[num][0], yh)], nn); via(m[num][0], yh, nn)\n'
    '    track([(m[num][0], yh), (xv, yh)], nn, layer=B)\n'
    '    to_adum(nn, ref, pin, xv, yh)\n'
    'for num, nn, pin, xt, yh in [(26, "MISO", 2, 30.4, 36.7), (27, "MOSI", 3, 29.3, 37.4)]:\n'
    '    track([(m[num][0], m[num][1] + 1.0), (m[num][0], yh)], nn); via(m[num][0], yh, nn)\n'
    '    track([(m[num][0], yh), (xt, yh)], nn, layer=B); via(xt, yh, nn)\n'
    '    yp = AP["U4"][pin][1]\n'
    '    track([(xt, yh), (xt, yp), (AP["U4"][pin][0] - 0.9, yp), AP["U4"][pin]], nn)',
    'for num, nn, ref, pin, xv, yh in [(24, "SCK", "U2", 3, 33.7, 35.3), (25, "CS", "U3", 3, 34.4, 36.0),\n'
    '                                   (26, "MISO", "U4", 2, 35.1, 36.7), (27, "MOSI", "U4", 3, 35.8, 37.4)]:\n'
    '    track([(m[num][0], m[num][1] + 1.0), (m[num][0], yh)], nn); via(m[num][0], yh, nn)\n'
    '    track([(m[num][0], yh), (xv, yh)], nn, layer=B)\n'
    '    to_adum(nn, ref, pin, xv, yh)')
# земля J3.4 через переходное; перемычка между двумя площадками 1 у SW1
rep('J4, J4P = header("J4", 16.5, HY, ["UART_TX", "UART_RX", "GND"], value="UART")',
    'track([J3P[4], (32.6, 0.9)], "GND", TRK, B); via(32.6, 0.9, "GND")\n'
    'J4, J4P = header("J4", 16.5, HY, ["UART_TX", "UART_RX", "GND"], value="UART")')
rep('track([(padpos(SW1, 1)[0] + 4.1, padpos(SW1, 1)[1]), (J2P[10][0], padpos(SW1, 1)[1]), J2P[10]], "NRST")',
    'track([padpos(SW1, 1), (padpos(SW1, 1)[0] + 4.1, padpos(SW1, 1)[1]), (J2P[10][0], padpos(SW1, 1)[1]), J2P[10]], "NRST")')
# сшивающие переходные
rep('(31.4, 29.0), (33.6, 11.6), (14.0, 44.6), (28.0, 44.6), (36.5, 44.6), (27.0, 18.0), (34.4, 1.0)]',
    '(31.4, 29.0), (33.0, 12.8), (14.0, 44.6), (28.0, 44.6), (36.5, 44.6), (27.0, 18.0)]')
io.open(p, 'w', encoding='utf-8').write(s)
print('patched r11')
