# -*- coding: utf-8 -*-
"""Проверка, что правка библиотеки не изменила опорный мост: раскладка, производные параметры и текст истории CST
для params_ref.json совпадают у langelib.py и у сохранённой копии langelib_before_mini.py."""
import importlib.util
import json
import sys

sys.path.insert(0, r"C:\WORK\lange")
import langelib as new

spec = importlib.util.spec_from_file_location("langelib_old", r"C:\WORK\lange\langelib_before_mini.py")
old = importlib.util.module_from_spec(spec)
spec.loader.exec_module(old)


class Rec:
    """Подмена проекта CST: собирает всё, что построитель пишет в историю и в параметры."""
    def __init__(self):
        self.h = []
        self.model3d = self
        self.schematic = self

    def add_to_history(self, name, code):
        self.h.append((name, code))

    def execute_vba_code(self, code, timeout=0):
        self.h.append(("vba", code))


for pf in ("params_ref.json", "params_gap085.json", "params_h071.json"):
    P = json.load(open(r"C:\WORK\lange\\" + pf, encoding="utf-8"))
    a, b = Rec(), Rec()
    old.build(a, dict(P), "fd")
    new.build(b, dict(P), "fd")
    strip = lambda h: [(n, "\n".join(l for l in c.splitlines() if not any(k in l for k in new.MINI))) for n, c in h]
    same = strip(a.h) == strip(b.h)
    extra = [l for n, c in b.h for l in c.splitlines() if any(('"%s"' % k) in l for k in new.MINI)]
    print(pf, "история совпадает:", same, "| новых строк параметров:", len(extra), "| ключ кэша:",
          old.cache_key(P, "fd") == new.cache_key(P, "fd"))
