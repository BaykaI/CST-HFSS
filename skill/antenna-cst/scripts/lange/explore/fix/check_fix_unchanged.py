# -*- coding: utf-8 -*-
"""Проверка, что правки после замечаний проверяющего не изменили модели итоговых вариантов (история CST та же,
кроме строки неиспользуемого параметра epsxy)."""
import importlib.util, json, sys
sys.path.insert(0, r"C:/WORK/lange")
import langelib as new
import langemini as mi
spec = importlib.util.spec_from_file_location("langelib_old", r"C:/WORK/lange/langelib_before_fix.py")
old = importlib.util.module_from_spec(spec); spec.loader.exec_module(old)
class Rec:
    def __init__(self):
        self.h = []; self.model3d = self; self.schematic = self
    def add_to_history(self, name, code): self.h.append((name, code))
    def execute_vba_code(self, code, timeout=0): self.h.append(("vba", code))
for pf in ("params_ref.json", "params_gap085.json", "params_mask.json", "params_short.json", "params_fold.json"):
    P = mi.prep(json.load(open(r"C:/WORK/lange/" + pf, encoding="utf-8")))
    Po = {k: v for k, v in P.items() if k != "epsxy"}
    a, b = Rec(), Rec()
    old.build(a, dict(Po), "fd"); new.build(b, dict(P), "fd")
    la = [l for n, c in a.h for l in c.splitlines()]
    lb = [l for n, c in b.h for l in c.splitlines()]
    diff = [l for l in lb if l not in la] + [l for l in la if l not in lb]
    print(pf, "строк", len(la), len(lb), "| отличия:", diff[:6], "| ключ кэша тот же:", old.cache_key(Po, "fd") == new.cache_key(P, "fd"))
