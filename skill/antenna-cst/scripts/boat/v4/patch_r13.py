# -*- coding: utf-8 -*-
"""Тринадцатый круг: убрать три перекрытия двориков (JX/D3, R5/Q4, C2/J5)."""
import io
p = 'v4_body_mid.py'; s = io.open(p, encoding='utf-8').read()
def rep(a, b, cnt=1):
    global s
    assert a in s, a[:70]
    s = s.replace(a, b, cnt)

rep('R5 = r0603("R5", 19.6, 10.4, "BUZ", "BUZ_B", 0, "1k")', 'R5 = r0603("R5", 19.6, 11.0, "BUZ", "BUZ_B", 0, "1k")')
rep('C2 = c0603("C2", 12.0, 38.6, "VBAT", "GND", 180, "1u")', 'C2 = c0603("C2", 12.0, 37.9, "VBAT", "GND", 180, "1u")')
rep('track([padpos(Q1, 2), (padpos(Q1, 2)[0], 38.6), padpos(C2, 1)], "VBAT", TRK)',
    'track([padpos(Q1, 2), (padpos(Q1, 2)[0], padpos(C2, 1)[1]), padpos(C2, 1)], "VBAT", TRK)')
rep('RA = place("Resistor_SMD", "R_2512_6332Metric", "RA", 62.0, 21.0, 0,', 'RA = place("Resistor_SMD", "R_2512_6332Metric", "RA", 62.0, 20.6, 0,')
rep('RB = place("Resistor_SMD", "R_2512_6332Metric", "RB", 62.0, 26.5, 0,', 'RB = place("Resistor_SMD", "R_2512_6332Metric", "RB", 62.0, 26.1, 0,')
rep('D3 = place("Diode_SMD", "D_SMB", "D3", 62.0, 31.0, 0,', 'D3 = place("Diode_SMD", "D_SMB", "D3", 62.0, 30.6, 0,')
io.open(p, 'w', encoding='utf-8').write(s)
print('patched r13')
# r13b: C2 обратно на 38,6 (на 37,9 упирался в переходное SCK), вместо этого J5 вниз на 41,7
