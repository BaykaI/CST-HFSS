# -*- coding: utf-8 -*-
import io
s = io.open("_body_v15.py", encoding="utf-8").read()
i = s.index('T("Полезен и набор из 19')
j = s.index('H2("Цена деления раскрыва")')
NEW = io.open("_p15_tab_block.txt", encoding="utf-8").read()
s = s[:i] + NEW + s[j:]
io.open("_body_v15.py", "w", encoding="utf-8").write(s)
print("ok")
