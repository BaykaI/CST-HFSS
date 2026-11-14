# -*- coding: utf-8 -*-
import io
s = io.open("_body_v15.py", encoding="utf-8").read()
i = s.index('_tw7 = _TW["7 лин. / 7 лин."]')
j = s.index('T("Для сравнения, в квадратной сетке при шаге 0,82λ')
s = s[:i] + io.open("_p15_tw_block.txt", encoding="utf-8").read() + s[j:]
# фраза о засветке в разд. двусторонней ДН больше не нужна, вводная — с указанием, что разд. отдельный
io.open("_body_v15.py", "w", encoding="utf-8").write(s)
print("ok")
