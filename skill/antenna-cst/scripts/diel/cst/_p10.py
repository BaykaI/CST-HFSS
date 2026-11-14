# -*- coding: utf-8 -*-
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\stand5.py")
s = p.read_text(encoding="utf-8")
rep = [
    ('("-7", "7"), ("yb-12", "yb"), ("cz-16", "41")), "slot"))', '("-7", "7"), ("yb-12", "yb"), ("cz-16", "44")), "slot"))'),
    ('("yb", "cy+9"), ("cz-10", "cz+10")) +', '("yb", "cy+9"), ("cz-10", "cz+4")) +'),
    ('("cz+10", "cz+13")) + "\\n" +', '("cz-13", "cz-10")) + "\\n" +'),
    ('("cy+7", "cy+11"), ("cz+7", "cz+10")) +', '("cy+7", "cy+11"), ("cz-10", "cz-7")) +'),
    ('("cy-4", "cy"), ("cz+7", "cz+10")) +', '("cy-4", "cy"), ("cz-10", "cz-7")) +'),
    ('      add(T, "11_Мотор-редуктор:mb2"))',
     '      add(T, "11_Мотор-редуктор:mb2") + "\\n" +\n'
     '      cut(T, cyl("mbh", "Cut", "Vacuum", "x", "4.5", ("55", "57"), "cy", "cz"), "mbh"))'),
]
for a, b in rep:
    assert a in s, a
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("ok")
