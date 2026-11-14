# -*- coding: utf-8 -*-
"""Однократная вставка ЕСКД-блока чертежей в ghpkg.py вместо прежнего блока «чертежи (drawlib)»."""
from pathlib import Path

p = Path(r"C:\WORK\gh_ant\ghpkg.py")
s = open(p, encoding="utf-8", newline="").read()
print("CR:", s.count("\r"), "CRLF:", s.count("\r\n"))
L = s.split("\n")
i0 = next(i for i, x in enumerate(L) if x.startswith("# чертежи (drawlib)")) - 1
i1 = next(i for i, x in enumerate(L) if x.startswith("# макрос CST 2024")) - 1
assert L[i0].startswith("# ====") and L[i1].startswith("# ===="), (L[i0], L[i1])
j = i1 - 1
while not L[j].strip():
    j -= 1
assert L[j].startswith('    doc.saveas(str(d / ("Разрез_'), L[j]
new = open(r"C:\WORK\gost_redo\gh_ant\new_draw_section.py", encoding="utf-8").read().rstrip("\n").split("\n")
L = L[:i0] + new + ["", ""] + L[i1:]
s = "\n".join(L)
s = s.replace("import struct\nimport sys\nimport time\n", "import struct\nimport sys\nimport textwrap\nimport time\n", 1)
s = s.replace('sys.path.insert(1, r"C:\\WORK\\rod143")          # drawlib (чертежи), pkglib (make_bas)',
              'sys.path.insert(1, r"C:\\WORK\\rod143")          # pkglib (make_bas, сечения STL); чертежи - C:\\WORK\\gostlib\\eskd.py')
open(p, "w", encoding="utf-8", newline="").write(s)
print("ok: заменены строки %d..%d" % (i0 + 1, i1))
