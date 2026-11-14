# -*- coding: utf-8 -*-
s = open("gen.py", encoding="utf-8").read()
if "zport" not in s:
    i0 = s.find("for i, (x, y, a, *_) in enumerate(PL, 1):")
    ins = open("_patch_stagger.py", encoding="utf-8").read().split("ins = '''")[1].split("'''")[0].replace("\\n", "\n")
    ins += '''import math
def phport(y, ph):                                                                   # порт выше на d: фаза меньше на β·d (β TE11 на 34 ГГц)
    if zport(y) == zF:
        return ph
    b = math.sqrt((2 * math.pi * 34 / 299.792458) ** 2 - (1.8412 / R0) ** 2)
    return ph - math.degrees(b * (zport(y) - zF))
'''
    s = s[:i0] + ins + s[i0:]
    s = s.replace("x - R0, x + R0, y - R0, y + R0, zF, zF)", "x - R0, x + R0, y - R0, y + R0, zport(y), zport(y))")
    old = '''% (i, p[2], (p[3] if len(p) > 3 else 0.0))'''
    assert old in s
    s = s.replace(old, '''% (i, p[2], phport(p[1], p[3] if len(p) > 3 else 0.0))''')
    open("gen.py", "w", encoding="utf-8").write(s)
print("ok")
