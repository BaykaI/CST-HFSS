# -*- coding: utf-8 -*-
"""Ветка F1: перенастройка схемы S1 (все платы односторонние, круглые кольцевые зазоры) по частотному решателю.
Геометрию строит генератор S1 (C:\\WORK\\cube_ant\\panel\\S1\\s1gen.py, не правится), здесь только сборка словаря P
по шести размерам p = [p8, r_d, r_i, r_jr, rp3, g2] при полной высоте 21 мм (g1 из g2), зазоры окна перемычки и
островка 0,3.
  python -B f1gen.py проверка     сверка сборки S1_e2 с исходным словарём"""
import copy
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

NAMES = ["p8", "r_d", "r_i", "r_jr", "rp3", "g2"]
P_E2 = [23.307, 28.435, 2.925, 0.881, 14.162, 4.974]
HFULL = 21.0
FIXED = dict(s_f=0.30, jwin=0.30)


def geo_kw(p, **extra):
    kw = dict(FIXED)
    for n, v in zip(NAMES, p):
        kw[n] = round(float(v), 4)
    kw["g1"] = round(G.g1_for(HFULL, kw["g2"]), 4)
    kw.update(extra)
    return kw


def make(p, desc="", dry=1, **extra):
    """Словарь P для cubelib по шести размерам; extra - любые ключи генератора S1 (eps, t_hb, t_db, dg1, dg2, etch...)."""
    kw = geo_kw(p, **extra)
    if not desc:
        desc = "F1 H%.2f: " % G.full_height(dict(G.BASE, **kw)) + ", ".join("%s %.3f" % (n, v) for n, v in zip(NAMES, p))
    kw["desc"] = desc
    if dry:
        kw["dry"] = 1
    P = G.build(**kw)
    P["x_p"] = [round(float(v), 4) for v in p]
    P["x_names"] = list(NAMES)
    return P, kw


def rules(p, **extra):
    return G.rules(geo_kw(p, **extra))


def check():
    m = json.load(open(r"C:\WORK\cube_ant\runs\S1_e2\metrics.json", encoding="utf-8"))
    A = m["params"]
    B, kw = make(P_E2, desc=A["desc"], dry=0)
    bad = 0
    for k in ("cu", "sheets", "slabs", "pins", "hf", "r_f", "t_p", "g_air", "Lp", "a_cube"):
        a, b = A.get(k), B.get(k)
        if json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True):
            print("отличие", k, a, b)
            bad += 1
    print("отличий от S1_e2:", bad, "| правила:", rules(P_E2), "| H", B["_H"])


if __name__ == "__main__":
    if sys.argv[1:] and sys.argv[1] == "проверка":
        check()
