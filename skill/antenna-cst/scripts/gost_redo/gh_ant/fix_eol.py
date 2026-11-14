# -*- coding: utf-8 -*-
"""ghpkg.py: единые окончания строк CRLF (как в исходнике) + import textwrap."""
p = r"C:\WORK\gh_ant\ghpkg.py"
s = open(p, encoding="utf-8", newline="").read().replace("\r\n", "\n").replace("\r", "\n")
if "\nimport textwrap\n" not in s:
    s = s.replace("import struct\nimport sys\nimport time\n", "import struct\nimport sys\nimport textwrap\nimport time\n", 1)
open(p, "w", encoding="utf-8", newline="").write(s.replace("\n", "\r\n"))
s2 = open(p, encoding="utf-8", newline="").read()
print("строк", s2.count("\r\n"), "одиночных LF", s2.count("\n") - s2.count("\r\n"), "textwrap", "\r\nimport textwrap\r\n" in s2)
