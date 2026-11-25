# -*- coding: utf-8 -*-
import io
p = r"C:/WORK/lange/minireport.py"
s = io.open(p, encoding="utf-8").read()
a = r'.replace(" с ёмкостной нагрузкой концов", "\nс ёмкостной\nнагрузкой")'
b = r'.replace(" с нагруженными концами", "\nс нагруженными\nконцами")'
assert s.count(a) == 1, s.count(a)
s = s.replace(a, b)
io.open(p, "w", encoding="utf-8", newline="\n").write(s)
print("ok")
