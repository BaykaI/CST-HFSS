# -*- coding: utf-8 -*-
"""Двенадцатый круг: убрать J2 (SWD 2×5, 1,27) — хватает J3 1×5. Место над кнопкой RESET освобождается."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

# сам разъём
rep('# ================================================================ РАЗЪЁМЫ: SWD 2×5 (J2), SWD 1×5 (J3), UART (J4)\n'
    'HY = 1.6\n'
    'J2 = place("Connector_PinHeader_1.27mm", "PinHeader_2x05_P1.27mm_Vertical_SMD", "J2", 29.8, 8.8, 0, "SWD 2x5",\n'
    '           {1: "3V3", 2: "SWDIO", 3: "GND", 4: "SWCLK", 5: "GND", 9: "GND", 10: "NRST"})\n'
    'J2P = {n: padpos(J2, n) for n in range(1, 11)}\n',
    '# ================================================================ РАЗЪЁМЫ: SWD 1×5 (J3), UART (J4); J2 2×5 убран (ред. 3)\n'
    'HY = 1.6\n')
# NRST: оставить только перемычку между двумя площадками 1 кнопки
rep('track([padpos(SW1, 1), (padpos(SW1, 1)[0] + 4.1, padpos(SW1, 1)[1]), (J2P[10][0], padpos(SW1, 1)[1]), J2P[10]], "NRST")',
    'track([padpos(SW1, 1), (padpos(SW1, 1)[0] + 4.1, padpos(SW1, 1)[1])], "NRST")')
# SWDIO: ветка к J2.2 не нужна
rep('track([J3P[2], (J3P[2][0], 2.9), (33.6, 2.9), (33.6, J2P[2][1]), (J2P[2][0] + 1.0, J2P[2][1])], "SWDIO")\n', '')
# SWCLK: по B прямо в J3.3
rep('track([(VX, m[4][1]), (22.5, m[4][1]), (22.5, 5.3), (34.4, 5.3), (34.4, J2P[4][1])], "SWCLK", layer=B); via(34.4, J2P[4][1], "SWCLK")\n'
    'track([(J3P[3][0], 5.3), J3P[3]], "SWCLK", layer=B)\n'
    'track([(34.4, J2P[4][1]), (J2P[4][0] + 1.0, J2P[4][1])], "SWCLK")\n',
    'track([(VX, m[4][1]), (22.5, m[4][1]), (22.5, 5.3), (J3P[3][0], 5.3), J3P[3]], "SWCLK", layer=B)\n')
# 3V3: магистраль заканчивается на отводе к зуммеру (y = BZY-3,8), без прыжка к J2.1
rep('track([padpos(U5, 2), (TX3, padpos(U5, 2)[1]), (TX3, 9.4)], "3V3", PWR); via(TX3, 9.4, "3V3")',
    'track([padpos(U5, 2), (TX3, padpos(U5, 2)[1]), (TX3, BZY - 3.8)], "3V3", PWR)')
rep('track([(TX3, 9.4), (TX3, 7.6)], "3V3", TRK, B); via(TX3, 7.6, "3V3")\n'
    'track([(TX3, 7.6), (TX3, 4.3), (J2P[1][0], 4.3), J2P[1]], "3V3", TRK)\n', '')
rep('# --- 3V3: LDO → магистраль сверху x=24.6 до y=9.4, B-прыжок, сверху к J2.1; VCC, C3, зуммер (B), J3.5 (B), Q2.S, ADuM',
    '# --- 3V3: LDO → магистраль сверху x=24.6 до отвода зуммера; VCC, C3, зуммер (B), J3.5 (B), Q2.S, ADuM')
rep('# --- NRST: pad17 → via (6.9,25.0) → B x=7.4 вверх → y=2.8 → J3.1; ветка B x=21.2 вниз → y=13.2 → via → SW1, J2.10',
    '# --- NRST: pad17 → via (6.9,25.0) → B x=7.4 вверх → y=2.8 → J3.1; сверху от J3.1 по y=3.5 вправо и вниз к SW1')
rep('# --- SWCLK: via → B x=22.9 вверх → y=5.3 → x=34.4 → via → J2.4; ответвление вниз в J3.3',
    '# --- SWCLK: via → B x=22.5 вверх → y=5.3 → J3.3')
rep('# --- SWDIO: via → B x=22.3 вверх → y=3.9 → J3.2; от J3.2 сверху y=2.9 → x=33.6 → J2.2',
    '# --- SWDIO: via → B x=21.9 вверх → y=3.9 → J3.2')
io.open(p, 'w', encoding='utf-8').write(s)
print('patched r12')
