# -*- coding: utf-8 -*-
"""Посадочное место TPS552852 (TI VAL0015A, WQFN-HR 15, 3,5 × 2,5 мм) по чертежу «Example board layout» SLVSI80.
Г-образные выводы 1, 4, 10, 13 — двумя прямоугольниками с одним номером."""
import os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'meteo.pretty', 'TI_VAL0015A_WQFN-HR-15_3.5x2.5mm.kicad_mod')
P = []                                   # (номер, x1, y1, x2, y2)
def L(num, sx, sy):                      # Г-образный угловой вывод; sx, sy — знаки угла
    P.append((num, sx * 1.96, sy * 1.08, sx * 1.39, sy * 0.62))
    P.append((num, sx * 1.61, sy * 1.45, sx * 1.39, sy * 0.62))
L('1', -1, -1); L('4', -1, 1); L('13', 1, -1); L('10', 1, 1)
for num, sx, yc in (('2', -1, -0.25), ('3', -1, 0.25), ('12', 1, -0.25), ('11', 1, 0.25)):
    P.append((num, sx * 1.96, yc - 0.125, sx * 1.36, yc + 0.125))
for num, xc in (('6', -0.5), ('7', 0.0), ('8', 0.5)):
    P.append((num, xc - 0.125, -1.45, xc + 0.125, 1.45))
for num, xc, y1, y2 in (('15', -1.0, -1.45, -0.40), ('5', -1.0, -0.15, 1.45), ('14', 1.0, -1.45, -0.40), ('9', 1.0, -0.15, 1.45)):
    P.append((num, xc - 0.125, y1, xc + 0.125, y2))
s = ['(footprint "TI_VAL0015A_WQFN-HR-15_3.5x2.5mm"', '  (version 20241229) (generator "make_fp.py") (layer "F.Cu")',
     '  (descr "TI VAL0015A WQFN-HR-15 3.5x2.5 mm (TPS552852), land pattern SLVSI80 4230381/B")', '  (attr smd)',
     '  (property "Reference" "REF**" (at 0 -2.6 0) (layer "F.SilkS") (effects (font (size 0.8 0.8) (thickness 0.12))))',
     '  (property "Value" "TPS552852" (at 0 2.6 0) (layer "F.Fab") (effects (font (size 0.8 0.8) (thickness 0.12))))']
for (x1, y1, x2, y2) in ((-1.75, -1.25, 1.75, 1.25),):
    s.append('  (fp_rect (start %.3f %.3f) (end %.3f %.3f) (stroke (width 0.1) (type solid)) (fill no) (layer "F.Fab"))' % (x1, y1, x2, y2))
s.append('  (fp_rect (start -2.21 -1.70) (end 2.21 1.70) (stroke (width 0.05) (type solid)) (fill no) (layer "F.CrtYd"))')
s.append('  (fp_circle (center -2.15 -1.75) (end -2.0 -1.75) (stroke (width 0.15) (type solid)) (fill yes) (layer "F.SilkS"))')
for num, x1, y1, x2, y2 in P:
    xa, xb, ya, yb = min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)
    s.append('  (pad "%s" smd rect (at %.4f %.4f) (size %.4f %.4f) (layers "F.Cu" "F.Paste" "F.Mask"))'
             % (num, (xa + xb) / 2, (ya + yb) / 2, xb - xa, yb - ya))
s.append(')')
open(OUT, 'w', encoding='utf-8').write('\n'.join(s) + '\n')
print('ok', len(P), 'площадок')
