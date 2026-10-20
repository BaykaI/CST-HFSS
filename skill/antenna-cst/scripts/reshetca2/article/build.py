# -*- coding: utf-8 -*-
import json
src = open("page_src.html", encoding="utf-8").read()
data = open("data.json", encoding="utf-8").read()
text = json.load(open("text.json", encoding="utf-8"))
out = src.replace("/*DATA*/null", data).replace("/*TEXT*/null", json.dumps(text, ensure_ascii=False))
open("rod_layouts.html", "w", encoding="utf-8").write(out)
print(len(out) // 1024, "КБ")
