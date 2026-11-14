# -*- coding: utf-8 -*-
"""Убрать держатель кабеля (поз. 14) и перенумеровать 15->14, 16->15, 17->16."""
from pathlib import Path

p = Path(r"C:\WORK\diel\cst\stand4.py")
s = p.read_text(encoding="utf-8")
assert "    cable4(H)\n" in s
s = s.replace("    cable4(H)\n", "")
for a, b in (("15_КВП1_покупной", "14_КВП1_покупной"), ("16_КВП2_покупной", "15_КВП2_покупной"),
             ('"17_Винты_М4"', '"16_Винты_М4"')):
    assert a in s, a
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")

p = Path(r"C:\WORK\diel\cst\make_viewer4.py")
s = p.read_text(encoding="utf-8")
i0, i1 = s.index('    14: ("Держатель кабеля"'), s.index('    15: ("КВП1')
s = s[:i0] + s[i1:]
for a, b in (('    15: ("КВП1', '    14: ("КВП1'), ('    16: ("КВП2', '    15: ("КВП2'), ('    17: ("Винты', '    16: ("Винты'),
             ("MOVE = {5, 6, 14, 16}", "MOVE = {5, 6, 15}"),
             ("13: (-30, 0, -25), 14: (0, 35, 45), 15: (0, 0, -75), 16: (0, 0, 85)}",
              "13: (-30, 0, -25), 14: (0, 0, -75), 15: (0, 0, 85)}"),
             ("(pos == 17 and", "(pos == 16 and"), ("elif pos == 17:", "elif pos == 16:"),
             ("pos in (15, 16, 17)", "pos in (14, 15, 16)")):
    assert a in s, a
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")
print("ok")
