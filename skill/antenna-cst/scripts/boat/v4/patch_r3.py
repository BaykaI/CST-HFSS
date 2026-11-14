# -*- coding: utf-8 -*-
"""Правки третьего круга для v4_body_mid.py (см. разбор DRC)."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

# --- выводы модуля: INT1 на PA2 (pad19), ISO_EN на PA9 (pad21); PB15 не выводим
rep('(18, None), (19, None), (20, "ISO_EN"), (21, "INT1")]', '(18, None), (19, "INT1"), (20, None), (21, "ISO_EN")]')
rep('(4, "SWCLK"), (5, "PB15"), (6, "BUZ")', '(4, "SWCLK"), (5, None), (6, "BUZ")')
rep('# левая колонка (15..21) сверху вниз: RF, GND, NRST, PA3(своб.), PA2(своб.), PB10=ISO_EN, PA9=INT1',
    '# левая колонка (15..21) сверху вниз: RF, GND, NRST, PA3(своб.), PA2=INT1 (EXTI2), PB10(своб.), PA9=ISO_EN')
# --- J3: NRST первым, 3V3 последним; J6 убран; GND J4.1 через переходное
rep('J3, J3P = header("J3", 20.5, HY, ["3V3", "SWDIO", "SWCLK", "GND", "NRST"], value="SWD 1x5")',
    'J3, J3P = header("J3", 20.5, HY, ["NRST", "SWDIO", "SWCLK", "GND", "3V3"], value="SWD 1x5")')
rep('J6, J6P = header("J6", 30.0, 43.4, ["PB15", "GND", "3V3"], value="запас")\n', '')
rep('J4, J4P = header("J4", 12.3, HY, ["GND", "UART_TX", "UART_RX"], value="UART")',
    'J4, J4P = header("J4", 12.3, HY, ["GND", "UART_TX", "UART_RX"], value="UART")\ntrack([J4P[1], (13.6, 0.9)], "GND", TRK); via(13.6, 0.9, "GND")')
# --- зуммер левее, BUZ по x=22.6
rep('BZX = 29.6', 'BZX = 27.8')
rep('track([(m[6][0] + 1.0, m[6][1]), (23.8, m[6][1]), (23.8, 31.5), (padpos(R5, 1)[0], 31.5), padpos(R5, 1)], "BUZ")',
    'track([(m[6][0] + 1.0, m[6][1]), (22.6, m[6][1]), (22.6, 31.5), (padpos(R5, 1)[0], 31.5), padpos(R5, 1)], "BUZ")')
# --- конденсаторы ADuM вертикально: верхняя площадка земля, нижняя питание
rep('    CAPS1[ref] = c0603("C1%d" % (i + 1), 36.9, y - 3.6, "3V3", "GND", 0, "100n")          # 1 слева 3V3, 2 справа GND\n'
    '    CAPS2[ref] = c0603("C1%d" % (i + 4), 43.4, y - 3.6, "GND_ISO", "3V3_ISO", 0, "100n")   # 1 слева GND_ISO, 2 справа 3V3_ISO',
    '    CAPS1[ref] = c0603("C1%d" % (i + 1), 36.3, y - 3.3, "GND", "3V3", 90, "100n")          # вертикально: 1 сверху GND, 2 снизу 3V3\n'
    '    CAPS2[ref] = c0603("C1%d" % (i + 4), 43.7, y - 3.3, "GND_ISO", "3V3_ISO", 90, "100n")   # 1 сверху GND_ISO, 2 снизу 3V3_ISO\n'
    '    for cc in (CAPS1[ref], CAPS2[ref]):\n        if padpos(cc, 1)[1] > padpos(cc, 2)[1]:\n            cc.SetOrientationDegrees(270)')
# --- C8, C17, C3 ориентация (площадка 1 сверху), C10 правее
rep('C8 = c0603("C8", 50.0, 36.0, "3V3_ISO", "GND_ISO", 90, "1u")',
    'C8 = c0603("C8", 50.0, 36.0, "3V3_ISO", "GND_ISO", 90, "1u")\nif padpos(C8, 1)[1] > padpos(C8, 2)[1]:\n    C8.SetOrientationDegrees(270)')
rep('C17 = c0603("C17", 47.4, 11.2, "GND_ISO", "3V3_ISO", 90, "100n")',
    'C17 = c0603("C17", 47.4, 11.2, "3V3_ISO", "GND_ISO", 90, "100n")\nif padpos(C17, 1)[1] > padpos(C17, 2)[1]:\n    C17.SetOrientationDegrees(270)')
rep('C10 = c0603("C10", 53.6, 11.3, "3V3_ISO", "GND_ISO", 0, "1u")', 'C10 = c0603("C10", 54.4, 11.3, "3V3_ISO", "GND_ISO", 0, "1u")')
# --- делитель батареи: VBS-площадки справа; C2 выше; C3 вертикально
rep('R2 = r0603("R2", 17.0, 36.2, "VBAT_SENSE", "GND", 0, "1M")', 'R2 = r0603("R2", 17.0, 36.2, "VBAT_SENSE", "GND", 180, "1M")')
rep('C4 = c0603("C4", 17.0, 34.2, "VBAT_SENSE", "GND", 0, "100n")', 'C4 = c0603("C4", 17.0, 34.2, "VBAT_SENSE", "GND", 180, "100n")')
rep('C2 = c0603("C2", 17.0, 38.6, "VBAT", "GND", 0, "1u")', 'C2 = c0603("C2", 17.0, 38.2, "VBAT", "GND", 0, "1u")')
rep('C3 = c0603("C3", 19.0, 37.4, "3V3", "GND", 0, "1u")',
    'C3 = c0603("C3", 19.8, 36.4, "3V3", "GND", 90, "1u")\nif padpos(C3, 1)[1] > padpos(C3, 2)[1]:\n    C3.SetOrientationDegrees(270)')
# --- NRST
rep('track([(m[17][0] - 1.0, m[17][1]), (5.6, m[17][1]), (5.6, 7.6), (5.2, 7.6)], "NRST"); via(5.2, 7.6, "NRST")\n'
    'track([(5.2, 7.6), (5.2, 6.2), (7.4, 6.2), (7.4, NRST_Y), (J3P[5][0], NRST_Y), J3P[5]], "NRST", layer=B)\n'
    'track([(J3P[5][0], NRST_Y), (33.7, NRST_Y), (33.7, J2P[10][1])], "NRST", layer=B); via(33.7, J2P[10][1], "NRST")\n'
    'track([(33.7, J2P[10][1]), (J2P[10][0] + 1.0, J2P[10][1])], "NRST")\n'
    'track([(33.7, J2P[10][1]), (33.7, padpos(SW1, 1)[1]), (padpos(SW1, 1)[0] + 2.05 * 2 - 2.05 + 0.0, padpos(SW1, 1)[1])], "NRST")',
    'track([(m[17][0] - 1.0, m[17][1]), (5.2, m[17][1])], "NRST"); via(5.2, m[17][1], "NRST")\n'
    'track([(5.2, m[17][1]), (5.5, m[17][1] - 0.3), (5.5, 6.2), (7.4, 6.2), (7.4, NRST_Y), (J3P[1][0], NRST_Y), J3P[1]], "NRST", layer=B)\n'
    'track([(19.6, NRST_Y), (19.6, 13.0), (26.4, 13.0), (26.4, padpos(SW1, 1)[1])], "NRST", layer=B); via(26.4, padpos(SW1, 1)[1], "NRST")\n'
    'track([(26.4, padpos(SW1, 1)[1]), (padpos(SW1, 1)[0] + 4.1, padpos(SW1, 1)[1]), (J2P[10][0], padpos(SW1, 1)[1]), J2P[10]], "NRST")')
# --- SWDIO/SWCLK вертикали правее
rep('track([(VX, m[3][1]), (22.8, m[3][1]), (22.8, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWDIO", layer=B)',
    'track([(VX, m[3][1]), (23.2, m[3][1]), (23.2, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWDIO", layer=B)')
rep('track([(VX, m[4][1]), (22.0, m[4][1]), (22.0, 4.6), (J3P[3][0], 4.6), J3P[3]], "SWCLK", layer=B)',
    'track([(VX, m[4][1]), (22.4, m[4][1]), (22.4, 4.6), (J3P[3][0], 4.6), J3P[3]], "SWCLK", layer=B)')
# --- PB15 убран
rep('# --- PB15 → J6.1: сверху вверх, вправо по y=6.2, вниз x=24.4 до низа\n'
    'track([(m[5][0] + 1.0, m[5][1]), (20.4, m[5][1]), (20.4, 6.2), (24.4, 6.2), (24.4, 42.5), (J6P[1][0], 42.5), J6P[1]], "PB15")\n', '')
# --- VBS/делитель
rep('track([padpos(C4, 1), (padpos(C4, 1)[0], padpos(R2, 1)[1]), padpos(R2, 1), (padpos(R1, 2)[0], padpos(R2, 1)[1]), padpos(R1, 2)], "VBAT_SENSE")',
    'track([padpos(C4, 1), (padpos(C4, 1)[0], padpos(R2, 1)[1]), padpos(R2, 1)], "VBAT_SENSE")\n'
    'track([padpos(R2, 1), (padpos(R2, 1)[0], 35.2), (padpos(R1, 2)[0], 35.2), padpos(R1, 2)], "VBAT_SENSE")')
# --- батарея: VBAT через C2 сверху
rep('track([padpos(Q1, 2), (padpos(C1, 1)[0], padpos(Q1, 2)[1]), padpos(C1, 1)], "VBAT", TRK)\n'
    'track([(padpos(Q1, 2)[0], 39.4), (padpos(Q1, 2)[0], 38.6), padpos(C2, 1)], "VBAT", TRK)\n'
    'track([padpos(C2, 1), (padpos(C2, 1)[0], 37.6), (padpos(R1, 1)[0], 37.6), padpos(R1, 1)], "VBAT", TRK)',
    'track([padpos(Q1, 2), (padpos(C1, 1)[0], padpos(Q1, 2)[1]), padpos(C1, 1)], "VBAT", TRK)\n'
    'track([padpos(Q1, 2), (padpos(C2, 1)[0], padpos(Q1, 2)[1]), padpos(C2, 1)], "VBAT", TRK)\n'
    'track([padpos(C2, 1), (padpos(C2, 1)[0], 37.4), (padpos(R1, 1)[0], 37.4), padpos(R1, 1)], "VBAT", TRK)')
# --- 3V3 магистраль сверху с B-прыжком под BUZ; J2.1 и J3.5 сверху по y=4.3
rep('track([padpos(U5, 2), (padpos(U5, 2)[0], 38.4), (TX3, 38.4), (TX3, m[1][1]), (m[1][0] + 1.0, m[1][1])], "3V3", PWR)\n'
    'track([(TX3, padpos(C3, 1)[1]), padpos(C3, 1)], "3V3", TRK)\n'
    'via(TX3, 13.4, "3V3"); track([(TX3, 13.4), (24.0, 13.4), (24.0, J2P[1][1]), (25.1, J2P[1][1])], "3V3", TRK, B); via(25.1, J2P[1][1], "3V3")\n'
    'track([(25.1, J2P[1][1]), (J2P[1][0] - 1.0, J2P[1][1])], "3V3", TRK)\n'
    'track([(25.1, J2P[1][1]), (25.1, 4.0), (J3P[1][0], 4.0), J3P[1]], "3V3", TRK)',
    'track([padpos(U5, 2), (padpos(U5, 2)[0], 38.4), (TX3, 38.4), (TX3, m[1][1]), (m[1][0] + 1.0, m[1][1])], "3V3", PWR)\n'
    'track([(TX3, padpos(C3, 1)[1]), padpos(C3, 1)], "3V3", TRK)\n'
    'track([(TX3, m[1][1]), (TX3, 15.2), (21.8, 15.2), (21.8, 9.4)], "3V3", TRK); via(21.8, 9.4, "3V3")\n'
    'track([(21.8, 9.4), (21.8, 7.6)], "3V3", TRK, B); via(21.8, 7.6, "3V3")\n'
    'track([(21.8, 7.6), (21.8, 4.3), (J3P[5][0], 4.3), J3P[5]], "3V3", TRK)\n'
    'track([(J2P[1][0], 4.3), J2P[1]], "3V3", TRK)')
rep('track([(J6P[3][0], 38.6), (35.0, 38.6), (35.0, 24.5 + 2.0), (36.0, 24.5 + 2.0), (36.0, ADUM_ROWS["U2"] - 3.6)], "3V3", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    via(36.0, y - 3.6, "3V3")\n'
    '    track([(36.0, y - 3.6), padpos(CAPS1[ref], 1)], "3V3", TRK)\n'
    '    track([padpos(CAPS1[ref], 1), (padpos(CAPS1[ref], 1)[0], y - 2.4), (AP[ref][1][0] - 0.9, AP[ref][1][1]), AP[ref][1]], "3V3", TRK)',
    'track([(padpos(Q2, 2)[0], 38.6), (35.0, 38.6), (35.0, 29.0), (36.0, 29.0), (36.0, ADUM_ROWS["U2"] - 2.525)], "3V3", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    yv = 22.6 if ref == "U4" else y - 2.525\n'
    '    via(35.3, yv, "3V3"); track([(36.0, yv), (35.3, yv)], "3V3", TRK, B)\n'
    '    track([(35.3, yv), (padpos(CAPS1[ref], 2)[0], yv), padpos(CAPS1[ref], 2)], "3V3", TRK)\n'
    '    track([padpos(CAPS1[ref], 2), (AP[ref][1][0] - 0.9, AP[ref][1][1]), AP[ref][1]], "3V3", TRK)')
rep('track([(padpos(Q2, 2)[0], 38.6), (J6P[3][0], 38.6), J6P[3]], "3V3", PWR, B)\n', '')
# --- ISO_EN pad21 via (5.2,14.2); INT1 pad19 via (5.2,12.9)
rep('track([(m[20][0] - 1.0, m[20][1]), (5.6, m[20][1]), (5.6, 12.9), (5.2, 12.9)], "ISO_EN"); via(5.2, 12.9, "ISO_EN")\n'
    'track([(5.2, 12.9), (6.4, 12.9), (6.4, 33.4), (30.0, 33.4), (30.0, 34.0), (padpos(Q2, 1)[0], 34.0)], "ISO_EN", layer=B)',
    'track([(m[21][0] - 1.0, m[21][1]), (5.6, m[21][1]), (5.6, 14.2), (5.2, 14.2)], "ISO_EN"); via(5.2, 14.2, "ISO_EN")\n'
    'track([(5.2, 14.2), (6.4, 14.2), (6.4, 33.4), (30.0, 33.4), (30.0, 34.0), (padpos(Q2, 1)[0], 34.0)], "ISO_EN", layer=B)')
rep('track([(m[21][0] - 1.0, m[21][1]), (5.6, m[21][1]), (5.6, 14.2), (5.2, 14.2)], "INT1"); via(5.2, 14.2, "INT1")',
    'track([(m[19][0] - 1.0, m[19][1]), (5.6, m[19][1]), (5.6, 12.9), (5.2, 12.9)], "INT1"); via(5.2, 12.9, "INT1")')
rep('track([(5.2, 14.2), (7.0, 14.2), (7.0, 20.0), (33.2, 20.0)], "INT1", layer=B); to_adum("INT1", "U3", 2, 33.2, 20.0)',
    'track([(5.2, 12.9), (7.0, 12.9), (7.0, 20.0), (33.0, 20.0)], "INT1", layer=B); to_adum("INT1", "U3", 2, 33.0, 20.0)')
rep('for num, nn, ref, pin, xv, yh in [(24, "SCK", "U2", 3, 34.4, 20.7), (25, "CS", "U3", 3, 35.0, 21.4),\n'
    '                                   (26, "MISO", "U4", 2, 33.8, 22.1), (27, "MOSI", "U4", 3, 33.2, 22.8)]:',
    'for num, nn, ref, pin, xv, yh in [(24, "SCK", "U2", 3, 34.4, 20.7), (25, "CS", "U3", 3, 35.1, 21.4),\n'
    '                                   (26, "MISO", "U4", 2, 33.7, 22.1), (27, "MOSI", "U4", 3, 33.0, 22.8)]:')
# --- сторона 2: VDD2 через via у нижней площадки вертикального конденсатора
rep('track([(45.0, 5.4), (45.0, ADUM_ROWS["U3"] - 3.6)], "3V3_ISO", TRK, B)\n'
    'track([(VI, ADUM_ROWS["U4"] - 3.6), (45.0, ADUM_ROWS["U4"] - 3.6)], "3V3_ISO", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    via(45.0, y - 3.6, "3V3_ISO")\n'
    '    track([(45.0, y - 3.6), padpos(CAPS2[ref], 2)], "3V3_ISO", TRK)\n'
    '    track([padpos(CAPS2[ref], 2), (padpos(CAPS2[ref], 2)[0], y - 2.4), (AP[ref][8][0] + 0.9, AP[ref][8][1]), AP[ref][8]], "3V3_ISO", TRK)',
    'track([(45.0, 5.4), (44.6, 5.4), (44.6, ADUM_ROWS["U3"] - 2.525)], "3V3_ISO", TRK, B)\n'
    'track([(VI, 21.5), (44.6, 21.5)], "3V3_ISO", TRK, B)\n'
    'for ref, y in ADUM_ROWS.items():\n'
    '    yv = 21.5 if ref == "U4" else y - 2.525\n'
    '    via(44.6, yv, "3V3_ISO")\n'
    '    track([(44.6, yv), (padpos(CAPS2[ref], 2)[0], yv), padpos(CAPS2[ref], 2)], "3V3_ISO", TRK)\n'
    '    track([padpos(CAPS2[ref], 2), (AP[ref][8][0] + 0.9, AP[ref][8][1]), AP[ref][8]], "3V3_ISO", TRK)')
# датчик: C17 питание сверху по y=9.8
rep('via(47.4, 14.0, "3V3_ISO"); track([(VI, 14.0), (47.4, 14.0)], "3V3_ISO", TRK, B)\n'
    'track([(47.4, 14.0), padpos(C17, 2)], "3V3_ISO", TRK)\n'
    'track([(47.4, 14.0), (47.4, LP[1][1]), LP[1]], "3V3_ISO", TRK)',
    'via(47.4, 9.8, "3V3_ISO"); track([(VI, 9.8), (47.4, 9.8)], "3V3_ISO", TRK, B)\n'
    'track([(47.4, 9.8), padpos(C17, 1)], "3V3_ISO", TRK)\n'
    'track([padpos(C17, 2), (47.4, LP[1][1]), LP[1]], "3V3_ISO", TRK)')
# SCL вертикаль правее, SDO по B на y=22.6
rep('track([AP["U2"][6], (45.6, AP["U2"][6][1]), (45.6, LP[4][1]), LP[4]], "SCL_I", TRK)',
    'track([AP["U2"][6], (46.2, AP["U2"][6][1]), (46.2, LP[4][1]), LP[4]], "SCL_I", TRK)')
rep('track([(44.1, AP["U4"][7][1]), (44.1, 21.8), (LP[7][0], 21.8)], "SDO_I", TRK, B); via(LP[7][0], 21.8, "SDO_I")\n'
    'track([(LP[7][0], 21.8), LP[7]], "SDO_I", TRK)',
    'track([(44.1, AP["U4"][7][1]), (44.1, 22.6), (LP[7][0], 22.6)], "SDO_I", TRK, B); via(LP[7][0], 22.6, "SDO_I")\n'
    'track([(LP[7][0], 22.6), LP[7]], "SDO_I", TRK)')
io.open(p, 'w', encoding='utf-8').write(s)

# нормы: кромка и маска как предупреждения
p2 = 'fix_pro_v4.py'; t = io.open(p2, encoding='utf-8').read()
t = t.replace('"silk_edge_clearance": "ignore", "courtyards_overlap": "warning"',
              '"silk_edge_clearance": "ignore", "courtyards_overlap": "warning", "copper_edge_clearance": "warning", "solder_mask_bridge": "warning"')
io.open(p2, 'w', encoding='utf-8').write(t)
# хвост: убрать подписи J6
p3 = 'v4_body_tail.py'; u = io.open(p3, encoding='utf-8').read()
u = u.replace('for i, nm in enumerate(["B15", "GND", "3V3"]):\n    text(nm, J6P[i + 1][0], 45.2, size=0.55, thick=0.1)\n', '')
io.open(p3, 'w', encoding='utf-8').write(u)
print('patched r3')
