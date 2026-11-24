# -*- coding: utf-8 -*-
"""Кэш признаков (sur_feat2.features, модель краевого поля) для всех прогонов: sur_featcache.json. Пересчёт только новых тегов."""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from sur_feat2 import features  # noqa: E402

DATA = os.path.join(HERE, "sur_data.json")
CACHE = os.path.join(HERE, "sur_featcache2.json")


def pkey(p):
    return json.dumps({k: p[k] for k in sorted(p) if p[k] is not None}, sort_keys=True)


def load_all(force=False):
    D = json.load(open(DATA, encoding="utf-8"))
    C = {} if force or not os.path.exists(CACHE) else json.load(open(CACHE, encoding="utf-8"))
    ch = False
    for r in D:
        if r["p"]["ms"] != 1:
            continue
        k = pkey(r["p"])
        if k not in C:
            C[k] = features({a: b for a, b in r["p"].items() if b is not None})
            ch = True
        r["X"] = C[k]
    if ch:
        json.dump(C, open(CACHE, "w", encoding="utf-8"))
    return D


if __name__ == "__main__":
    D = load_all(force="force" in sys.argv)
    print(len(D), "прогонов, признаки в", CACHE)
