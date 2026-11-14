# -*- coding: utf-8 -*-
"""Направляющие: центрирующий поясок Ø10 h6 x 4 + резьба М8 x 6 в стойке порта 1 (вместо голой резьбы М10)."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\stand4.py")
s = p.read_text(encoding="utf-8")
old = '''    for i, sx in enumerate(("-rx", "rx"), 1):
        zr = ("(%s)-10" % zp[1], zp[1]) if sign < 0 else zp
        H("%s отв направляющей %d" % (name, i), cut(T, cyl("rh%d_%s" % (i, name), "Cut", "Vacuum", "z",
                                                           "4.25" if sign < 0 else "8", zr, sx, "0"), "rh%d_%s" % (i, name)))'''
new = '''    for i, sx in enumerate(("-rx", "rx"), 1):
        if sign < 0:   # порт 1: отверстие Ø10 H7 глубиной 4 под поясок вала + резьба М8 (сверло 6,8) глубиной 7
            H("%s отв направляющей %d" % (name, i),
              cut(T, cyl("rh%d_%s" % (i, name), "Cut", "Vacuum", "z", "5", ("(%s)-4" % zp[1], zp[1]), sx, "0"),
                  "rh%d_%s" % (i, name)) + "\\n" +
              cut(T, cyl("rt%d_%s" % (i, name), "Cut", "Vacuum", "z", "3.4", ("(%s)-11" % zp[1], "(%s)-4" % zp[1]), sx, "0"),
                  "rt%d_%s" % (i, name)))
        else:          # порт 2: отверстие Ø16 под втулку
            H("%s отв направляющей %d" % (name, i), cut(T, cyl("rh%d_%s" % (i, name), "Cut", "Vacuum", "z", "8", zp, sx, "0"),
                                                        "rh%d_%s" % (i, name)))'''
assert old in s, "port"
s = s.replace(old, new)
old = '''          "\\n" + cyl(nm + "t", "07_Направляющие", "Сталь", "z", "4.25", ("-Lb-10", "-Lb"), sx, "0") +'''
new = '''          "\\n" + cyl(nm + "t", "07_Направляющие", "Сталь", "z", "5", ("-Lb-4", "-Lb"), sx, "0") +
          add("07_Направляющие:" + nm, "07_Направляющие:%st" % nm) +
          "\\n" + cyl(nm + "m", "07_Направляющие", "Сталь", "z", "4", ("-Lb-10", "-Lb-4"), sx, "0") +
          add("07_Направляющие:" + nm, "07_Направляющие:%sm" % nm) +'''
assert old in s, "rod"
s = s.replace(old, new)
# прежний add для "t" остаётся следующей строкой - убираем дубль
s = s.replace('''          add("07_Направляющие:" + nm, "07_Направляющие:%sm" % nm) +
          add("07_Направляющие:" + nm, "07_Направляющие:%st" % nm))''',
              '''          add("07_Направляющие:" + nm, "07_Направляющие:%sm" % nm))''')
p.write_text(s, encoding="utf-8")

p = Path(r"C:\WORK\diel\cst\make_viewer4.py")
s = p.read_text(encoding="utf-8")
old = "\"Ввёрнуты в порт 1, сзади — резьба М10 с гайками, держащими заднюю стойку."
assert old in s
s = s.replace(old, "\"Спереди — центрирующий поясок Ø10 h6 в отверстие H7 стойки порта 1 (положение ±0,01 мм), уступ Ø12 "
                   "упирается в торец (перпендикулярность), резьба М8 только стягивает. Сзади — резьба М10 с гайкой, "
                   "держащей заднюю стойку.")
p.write_text(s, encoding="utf-8")
print("ok")
