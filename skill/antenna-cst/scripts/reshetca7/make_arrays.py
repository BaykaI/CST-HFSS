# -*- coding: utf-8 -*-
"""Покомпонентные спецификации решёток: 4 излучателя × шаги × 5 расстановок -> specs/pp_<расст>_d<шаг>_<изл>.json, queue_pp.txt.
Расстановки: p28 — крест 28 (центр 2×2 + плечи 2×3), g21 — 5×5 без углов, g25 — 5×5, g32 — 6×6 без углов, g36 — 6×6.
Пластина: край на 3 мм дальше наружного диаметра крайних трубок.  python make_arrays.py [шаги через запятую] [типы]"""
import json
import sys

ARGS = sys.argv[1:]
sys.argv = [sys.argv[0], "cone"]                 # opt_rad читает тип из argv при импорте
import opt_rad as OR  # noqa: E402
sys.path.insert(0, ".")
import layouts as LY  # noqa: E402

STEPS = [float(s) for s in ARGS[0].split(",")] if ARGS else [7.2, 8.0, 9.0]
RADS = ARGS[1].split(",") if len(ARGS) > 1 else ["short", "cone", "prof2", "dome"]
KINDS = ARGS[2].split(",") if len(ARGS) > 2 else ["p28", "g21", "g25", "g32", "g36"]
RAD_TAG = {"stepcone": "G", "prof3": "P", "short": "U", "step2": "S", "cone": "K", "prof2": "P", "dome": "D", "step": "S", "prof": "P"}


def cross28(d):
    pts = []
    for y in (d / 2, -d / 2):
        for k in (1, 3, 5, 7):
            pts += [[k * d / 2, y], [-k * d / 2, y]]
    for x in (d / 2, -d / 2):
        for k in (3, 5, 7):
            pts += [[x, k * d / 2], [x, -k * d / 2]]
    return [[round(x, 4), round(y, 4), 1.0] for x, y in sorted(pts)]


def layout(kind, d):
    if kind == "p20":
        return [[round(x, 4), round(y, 4), 1.0] for x, y, _ in sorted(LY.plus(d))]
    if kind == "p28":
        return cross28(d)
    n, cut = {"g21": (5, 1), "g25": (5, 0), "g32": (6, 1), "g36": (6, 0)}[kind]
    return [[x, y, 1.0] for x, y, _ in LY.grid(n, d, cut_corners=cut)]


def tag(d):
    return ("%g" % d).replace(".", "p")


q = []
for rad in RADS:
    best = json.load(open(r"work\opt_%s.json" % rad, encoding="utf-8"))["best"][0]
    el = OR.elem(best, rad)
    for d in STEPS:
        for kind in KINDS:
            L = layout(kind, d)
            name = "pp_%s_d%s_%s" % (kind, tag(d), RAD_TAG[rad])
            s = {"name": name, "layout": L, "elem": el, "metal": "plate_tubes", "plate_t": 2.0, "plate_margin": 3.0, "mesh": 12,
                 "sym": "none", "eps": 2.4, "tand": 0.0055, "fr": [33, 34, 35],
                 "matrix": {"layout": kind, "pitch": d, "elem": RAD_TAG[rad]},
                 "exc_ports": [i for i, (x, y, _) in enumerate(L, 1) if x > -1e-6 and y > -1e-6]}
            json.dump(s, open(r"specs\%s.json" % name, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
            q.append(name)
open("queue_pp.txt", "w", newline="\n").write("\n".join(q) + "\n")
print(len(q), "спецификаций")
