# -*- coding: utf-8 -*-
"""Исправление путей в HOWTO.md (heredoc съел обратные слэши) и строки про чертежи в BRIEF.md."""
from pathlib import Path

h = Path(r"C:\WORK\gh_ant\HOWTO.md")
s = h.read_bytes().decode("utf-8")
i = s.index("## Чертежи — по ЕСКД")
head, tail = s[:i], s[i:]
tail = tail.replace("\r", "\\r")                     # \r в «gh_ant\redraw.py» стал возвратом каретки
tail = tail.replace("gh_ant\\redraw.py", "gh_ant\\redraw.py")
h.write_bytes((head + tail).encode("utf-8"))
print([l for l in tail.splitlines() if "redraw" in l])

b = Path(r"C:\WORK\gh_ant\BRIEF.md")
t = b.read_text(encoding="utf-8")
old = r"НИКАКИХ наездов текста на линии/размеры/текст (C:\WORK\rod143\drawlib.py: Sheet.check())"
new = r"НИКАКИХ наездов текста на линии/размеры/текст (листы — по ЕСКД, C:\WORK\gostlib\eskd.py; ghpkg.check_sheet)"
if old in t:
    b.write_text(t.replace(old, new), encoding="utf-8")
    print("BRIEF ok")
else:
    print("BRIEF: строка не найдена", new in t)
