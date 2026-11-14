# -*- coding: utf-8 -*-
"""Задняя стойка: убрать окно 40x28 (пережиток v2), отверстия под направляющие Ø12,2 с зазором."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\stand4.py")
s = p.read_text(encoding="utf-8")
old = ''' + "\\n" +
      cut(T, brick("rop", "Cut", "Vacuum", ("-20", "20"), ("-14", "14"), ("Li+Lb+Tp+Lr-12", "Li+Lb+Tp+Lr")), "rop"))'''
assert old in s, "rop"
s = s.replace(old, ")")
old = '''cut(T, cyl("rph%d" % i, "Cut", "Vacuum", "z", "rd/2",'''
assert old in s
s = s.replace(old, '''cut(T, cyl("rph%d" % i, "Cut", "Vacuum", "z", "rd/2+0.1",''')
p.write_text(s, encoding="utf-8")
print("ok")
