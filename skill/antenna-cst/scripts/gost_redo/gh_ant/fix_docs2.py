# -*- coding: utf-8 -*-
"""HOWTO.md: убрать буквальные «\\r» в концах строк раздела ЕСКД, окончания строк — CRLF (как в исходнике)."""
from pathlib import Path

h = Path(r"C:\WORK\gh_ant\HOWTO.md")
s = h.read_bytes().decode("utf-8").replace("\r\n", "\n")
BS_R = "\\" + "r"                       # обратный слэш + буква r
lines = [l[:-2] if l.endswith(BS_R) else l for l in s.split("\n")]
s = "\n".join(lines)
h.write_bytes(s.replace("\n", "\r\n").encode("utf-8"))
t = h.read_bytes().decode("utf-8")
print("буквальных \\r в конце строк:", sum(1 for l in t.split("\r\n") if l.endswith(BS_R)))
print([l for l in t.split("\r\n") if "redraw" in l])
