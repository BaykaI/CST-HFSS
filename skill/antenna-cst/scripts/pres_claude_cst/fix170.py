# -*- coding: utf-8 -*-
p = r"C:\WORK\pres_claude_cst\build_deck.py"
L = open(p, encoding="utf-8").read().split("\n")
i = next(k for k, l in enumerate(L) if l.startswith('text(s, M, 178, 540, 70, "'))
L[i] = L[i] + "\\n" + L[i + 1]
del L[i + 1]
src = "\n".join(L)
src = src.replace('[("70", "вариантов\\nза ночь")', '[("77", "вариантов\\nза ночь")')
open(p, "w", encoding="utf-8").write(src)
import ast
ast.parse(src)
print("ok", L[i][:90])
