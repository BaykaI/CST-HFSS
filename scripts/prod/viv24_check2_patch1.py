# -*- coding: utf-8 -*-
p = r"C:\WORK\prod\viv24\make_package.py"
s = open(p, encoding="utf-8").read()
R = [
# лист 1
(r'''    ax.annotate("SMA-розетка торцевая", (-3.2, -6), (-44, -6), fontsize=7.5, ha="left", va="center",
                arrowprops=dict(arrowstyle="->", lw=0.5))''',
 r'''    ax.annotate("SMA-розетка\nторцевая", (-3.3, -6), (-48, -6), fontsize=7.5, ha="right", va="center",
                arrowprops=dict(arrowstyle="->", lw=0.5, shrinkA=2, shrinkB=0))'''),
('asx.set_ylim(-5.0, 4.4)', 'asx.set_ylim(-5.7, 4.4)'),
('asx.text(0, -3.7, "Медь: Top', 'asx.text(0, -4.35, "Медь: Top'),
('asx.text(0, -4.35, "переходы D1,0.', 'asx.text(0, -5.0, "переходы D1,0.'),
# лист 2, общий вид: единообразно 2 знака
('hdim(ax, X0, Y1, -36, 170.38, 181, mm(9.5, 1), pad=1.0)', 'hdim(ax, X0, Y1, -36, 170.38, 181, mm(9.5), pad=1.0)'),
('vdim(ax, -36, 157.38, -36, 170.38, X0 - 4, mm(13.0, 1), pad=1.0)', 'vdim(ax, -36, 157.38, -36, 170.38, X0 - 4, mm(13.0), pad=1.0)'),
# лист 2, узел А: тексты не на осевой, 1,10 вынесен влево
(r'''    hdim(az, -1.2, 0, 1.2, 0, -1.2, mm(2.4), **k)
    hdim(az, 2.3, 0, 7.3, 0, -1.2, mm(5.0), **k)''',
 r'''    hdim(az, -1.2, 0, 1.2, 0, -1.2, mm(2.4), tpos=0.27, **k)
    hdim(az, 2.3, 0, 7.3, 0, -1.2, mm(5.0), **k)'''),
('    hdim(az, -2.3, 0, -1.2, 0, -2.6, mm(1.1), **k)', '    hdim(az, -2.3, 0, -1.2, 0, -2.6, mm(1.1), tpos=-0.15, ha="right", **k)'),
('    hdim(az, -1.2, 0, 0, 0, -2.6, mm(1.2), **k)', '    hdim(az, -1.2, 0, 0, 0, -2.6, mm(1.2), tpos=0.45, **k)'),
('    hdim(az, -1.375, 5.38, 1.375, 5.38, 7.0, mm(2.75), **k)', '    hdim(az, -1.375, 5.38, 1.375, 5.38, 7.0, mm(2.75), tpos=0.27, **k)'),
# лист 3
('hdim(ax, -20, 0, 20, 0, -8, mm(40.0, 1), pad=1.0)', 'hdim(ax, -20, 0, 20, 0, -8, mm(40.0), pad=1.0)'),
('hdim(ax, 36, 170.38, X1, Y1, 181, mm(9.5, 1), pad=1.0)', 'hdim(ax, 36, 170.38, X1, Y1, 181, mm(9.5), pad=1.0)'),
('vdim(ax, 36, 157.38, 36, 170.38, X1 + 4, mm(13.0, 1), pad=1.0)', 'vdim(ax, 36, 157.38, 36, 170.38, X1 + 4, mm(13.0), pad=1.0)'),
(r'''    vdim(ax, 20, 0, 20, 5.38, 27, mm(5.38), pad=1.0)''',
 r'''    vdim(ax, 20, 0, 20, 5.38, 27, "", pad=1.0)
    ax.text(28.2, 2.69, mm(5.38), fontsize=7.5, ha="left", va="center")          # горизонтально: по высоте влезает в 5,38'''),
(r'''    ax.annotate("сужение земли %s\n(y=45,38)" % mm(WMIN_BOT[0]), (1.9, 45.4), (-30, 48), fontsize=7.5, ha="center",
                arrowprops=dict(arrowstyle="->", lw=0.5))''',
 r'''    ax.annotate("сужение земли %s\n(y = 45,38)" % mm(WMIN_BOT[0]), (-1.95, 45.4), (-24, 62), fontsize=7.5, ha="center",
                va="center", arrowprops=dict(arrowstyle="->", lw=0.5, shrinkA=3, shrinkB=0))'''),
('"У торца разъёма - полоса земли 40,0 x 5,38 мм', '"У торца разъёма - полоса земли 40,00 x 5,38 мм'),
# лист 4
(r'"Кромки плеч - плавные кривые раскрыва; в DXF/Gerber заданы ломаной с шагом 0,2-0,6 мм.\n"',
 r'"Кромки плеч в исходных DXF_corr - ломаная из отрезков 0,2-1,9 мм (дуг нет); Gerber, DXF и модель CST - она же.\n"'),
('# DXF чертежа: слои TOP, BOTTOM, OUTLINE, HOLES (точные дуги через bulge), координаты модели',
 '# DXF чертежа: слои TOP, BOTTOM, OUTLINE, HOLES; кромки - та же ломаная, что в DXF_corr (дуг в контурах меди нет), координаты модели'),
]
for a, b in R:
    assert s.count(a) == 1, a[:80]
    s = s.replace(a, b)
open(p, "w", encoding="utf-8").write(s)
print("ok", len(R))
