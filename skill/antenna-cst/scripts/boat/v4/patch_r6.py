# -*- coding: utf-8 -*-
"""Шестой круг: зазоры у колонки переходных, питание VDD_IO, земля C9, переходные земли конденсаторов стороны 2."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

rep('track([(VX, m[3][1]), (20.3, m[3][1]), (20.3, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWDIO", layer=B)',
    'track([(VX, m[3][1]), (20.0, m[3][1]), (20.0, 3.9), (J3P[2][0], 3.9), J3P[2]], "SWDIO", layer=B)')
rep('track([(19.6, NRST_Y), (19.6, 13.0), (26.4, 13.0), (26.4, padpos(SW1, 1)[1])], "NRST", layer=B)',
    'track([(19.2, NRST_Y), (19.2, 13.0), (26.4, 13.0), (26.4, padpos(SW1, 1)[1])], "NRST", layer=B)')
rep('via(47.0, 14.9, "3V3_ISO"); track([(VI, 14.9), (47.0, 14.9)], "3V3_ISO", TRK, B)\n'
    'track([(47.0, 14.9), (47.0, LP[1][1]), LP[1]], "3V3_ISO", TRK)',
    'via(47.0, 14.3, "3V3_ISO"); track([(VI, 14.3), (47.0, 14.3)], "3V3_ISO", TRK, B)\n'
    'track([(47.0, 14.3), (47.0, LP[1][1]), LP[1]], "3V3_ISO", TRK)')
rep('via(52.0, 12.3, "3V3_ISO"); track([(VI, 12.3), (52.0, 12.3)], "3V3_ISO", TRK, B)\n'
    'track([(52.0, 12.3), (padpos(C10, 1)[0], 12.3), padpos(C10, 1), (padpos(C10, 1)[0], 10.4), (padpos(C9, 1)[0], 10.4), padpos(C9, 1)], "3V3_ISO", TRK)',
    'via(52.6, 12.6, "3V3_ISO"); track([(VI, 12.6), (52.6, 12.6)], "3V3_ISO", TRK, B)\n'
    'track([(52.6, 12.6), (padpos(C10, 1)[0], 12.6), padpos(C10, 1), (padpos(C10, 1)[0], 10.4), (padpos(C9, 1)[0], 10.4), padpos(C9, 1)], "3V3_ISO", TRK)')
rep('track([padpos(C9, 2), (padpos(C9, 2)[0], 10.1)], "GND_ISO", TRK); via(padpos(C9, 2)[0], 10.1, "GND_ISO")',
    'track([padpos(C9, 2), (padpos(C9, 2)[0], 12.5)], "GND_ISO", TRK); via(padpos(C9, 2)[0], 12.5, "GND_ISO")')
rep('for ref, vy in [("U2", 3.8), ("U3", 10.8), ("U4", 19.4)]:\n    vx = 43.3 if ref == "U4" else 43.7',
    'for ref, vy in [("U2", 3.6), ("U3", 10.5), ("U4", 19.0)]:\n    vx = 43.3 if ref == "U4" else 43.7')
io.open(p, 'w', encoding='utf-8').write(s)
print('patched r6')
