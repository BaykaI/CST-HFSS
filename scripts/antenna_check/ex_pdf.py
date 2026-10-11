# -*- coding: utf-8 -*-
"""Грубое извлечение текста из PDF без сторонних библиотек."""
import sys, zlib, re

raw = open(sys.argv[1], "rb").read()
chunks = []
for m in re.finditer(rb"stream\r?\n(.*?)endstream", raw, re.S):
    data = m.group(1)
    try:
        data = zlib.decompress(data)
    except Exception:
        continue
    for t in re.findall(rb"\(((?:[^()\\]|\\.)*)\)", data):
        chunks.append(t.replace(b"\\(", b"(").replace(b"\\)", b")").replace(b"\\\\", b"\\"))
text = b" ".join(chunks)
for enc in ("utf-8", "cp1251"):
    try:
        print(text.decode(enc))
        break
    except UnicodeDecodeError:
        continue
else:
    open(sys.argv[2],"w",encoding="utf-8").write(text.decode("cp1251",errors="replace")); print("fallback")
