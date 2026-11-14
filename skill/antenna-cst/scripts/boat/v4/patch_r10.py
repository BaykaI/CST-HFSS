# -*- coding: utf-8 -*-
"""Десятый круг (SMA в середине торца): J3/J4 правее, NRST по верху справа, зуммер левее, делитель на x=26,4, Q2 правее."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

# разъёмы
rep('J3, J3P = header("J3", 23.2, HY, ["NRST", "SWDIO", "SWCLK", "GND", "3V3"], value="SWD 1x5")\n'
    'track([J3P[4], (J3P[4][0], 3.0), (34.6, 3.0), (35.0, 2.6)], "GND", TRK, B); via(35.0, 2.6, "GND")\n'
    'J4, J4P = header("J4", 15.5, HY, ["UART_TX", "UART_RX", "GND"], value="UART")',
    'J3, J3P = header("J3", 24.0, HY, ["NRST", "SWDIO", "SWCLK", "GND", "3V3"], value="SWD 1x5")\n'
    'J4, J4P = header("J4", 16.5, HY, ["UART_TX", "UART_RX", "GND"], value="UART")')
# зуммер левее, делитель на 26,4, Q2 правее, C2 развернуть
rep('BZX, BZY = 29.4, 20.6', 'BZX, BZY = 28.8, 20.6')
rep('R2 = r0603("R2", 27.2, 30.0, "VBAT_SENSE", "GND", 180, "1M")\nC4 = c0603("C4", 27.2, 32.0, "VBAT_SENSE", "GND", 180, "100n")\nR1 = r0603("R1", 27.2, 34.0, "VBAT", "VBAT_SENSE", 0, "1M")',
    'R2 = r0603("R2", 26.4, 30.0, "VBAT_SENSE", "GND", 180, "1M")\nC4 = c0603("C4", 26.4, 32.0, "VBAT_SENSE", "GND", 180, "100n")\nR1 = r0603("R1", 26.4, 34.0, "VBAT", "VBAT_SENSE", 0, "1M")')
rep('Q2 = sot23("Q2", 31.6, 36.6, "ISO_EN", "3V3", "3V3_SW", 0, "SI2301")', 'Q2 = sot23("Q2", 32.6, 36.6, "ISO_EN", "3V3", "3V3_SW", 0, "SI2301")')
rep('C2 = c0603("C2", 12.0, 38.6, "VBAT", "GND", 0, "1u")', 'C2 = c0603("C2", 12.0, 38.6, "VBAT", "GND", 180, "1u")')
# NRST: без B-ветки; от J3.1 сверху по y=3,5 вправо до x=29,8, вниз к SW1 и J2.10
rep('track([(21.2, NRST_Y), (21.2, padpos(SW1, 1)[1]), (26.4, padpos(SW1, 1)[1])], "NRST", layer=B); via(26.4, padpos(SW1, 1)[1], "NRST")\n'
    'track([(26.4, padpos(SW1, 1)[1]), (padpos(SW1, 1)[0] + 4.1, padpos(SW1, 1)[1]), (J2P[10][0], padpos(SW1, 1)[1]), J2P[10]], "NRST")',
    'track([J3P[1], (J3P[1][0], 3.5), (29.8, 3.5), (29.8, 12.2), (padpos(SW1, 1)[0], 12.2), padpos(SW1, 1)], "NRST")\n'
    'track([(padpos(SW1, 1)[0] + 4.1, padpos(SW1, 1)[1]), (J2P[10][0], padpos(SW1, 1)[1]), J2P[10]], "NRST")')
# SWDIO/SWCLK вертикали левее
rep('track([(VX, m[3][1]), (22.3, m[3][1]), (22.3, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWDIO", layer=B)',
    'track([(VX, m[3][1]), (21.9, m[3][1]), (21.9, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWDIO", layer=B)')
rep('track([(VX, m[4][1]), (22.9, m[4][1]), (22.9, 5.3), (34.4, 5.3), (34.4, J2P[4][1])], "SWCLK", layer=B); via(34.4, J2P[4][1], "SWCLK")',
    'track([(VX, m[4][1]), (22.5, m[4][1]), (22.5, 5.3), (34.4, 5.3), (34.4, J2P[4][1])], "SWCLK", layer=B); via(34.4, J2P[4][1], "SWCLK")')
# BUZ_C по x=25,5
rep('track([padpos(Q4, 3), (26.0, padpos(Q4, 3)[1]), (26.0, BZY + 3.8), (BZX, BZY + 3.8)], "BUZ_C")',
    'track([padpos(Q4, 3), (25.5, padpos(Q4, 3)[1]), (25.5, BZY + 3.8), (BZX, BZY + 3.8)], "BUZ_C")')
# INT1 по B x=6,1
rep('track([(6.9, 28.6), (6.5, 29.0), (6.5, 34.6), (33.0, 34.6)], "INT1", layer=B); to_adum("INT1", "U3", 2, 33.0, 34.6)',
    'track([(6.9, 28.6), (6.1, 29.0), (6.1, 34.6), (33.0, 34.6)], "INT1", layer=B); to_adum("INT1", "U3", 2, 33.0, 34.6)')
# 3V3 по B: x=35,0 ниже y=29, выше 35,4; J3.5 по y=0,9
rep('track([(padpos(Q2, 2)[0], 38.2), (35.4, 38.2), (35.4, 0.9), (J3P[5][0], 0.9), J3P[5]], "3V3", TRK, B)',
    'track([(padpos(Q2, 2)[0], 38.2), (35.0, 38.2), (35.0, 29.0), (35.4, 29.0), (35.4, 0.9), (J3P[5][0], 0.9), J3P[5]], "3V3", TRK, B)')
# ISO_EN к затвору Q2 (теперь x=31,66)
rep('track([(32.06, 33.4), (32.06, 34.4), (padpos(Q2, 1)[0], 34.4), padpos(Q2, 1)], "ISO_EN")',
    'track([(32.06, 33.4), (32.06, 34.4), (padpos(Q2, 1)[0], 34.4), padpos(Q2, 1)], "ISO_EN")')
rep('track([padpos(Q2, 3), (33.4, padpos(Q2, 3)[1]), (33.4, 34.2), (DCP["3V3_SW"][0], 34.2), DCP["3V3_SW"]], "3V3_SW", PWR)',
    'track([padpos(Q2, 3), (34.4, padpos(Q2, 3)[1]), (34.4, 34.2), (DCP["3V3_SW"][0], 34.2), DCP["3V3_SW"]], "3V3_SW", PWR)')
# сшивающие переходные
rep('for gx, gy in [(1.0, 1.0), (1.0, 14.0), (1.0, 31.0), (1.0, 36.0), (10.0, 8.0), (16.0, 12.0), (34.0, 30.0), (33.6, 10.0), (14.0, 44.6), (28.0, 44.6), (36.5, 44.6), (26.0, 17.0), (35.0, 2.6 + 9.0)]:',
    'for gx, gy in [(1.0, 1.0), (1.0, 14.0), (1.0, 31.0), (1.0, 36.0), (10.0, 8.0), (13.0, 13.5), (31.4, 29.0), (33.6, 11.6), (14.0, 44.6), (28.0, 44.6), (36.5, 44.6), (27.0, 18.0), (34.4, 1.0)]:')
io.open(p, 'w', encoding='utf-8').write(s)
print('patched r10')
