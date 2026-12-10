# -*- coding: utf-8 -*-
"""Серия A: физика наклона луча на кубе 300 (TD, видеокарта). Антенна FS_c3 (итог 29.11) как есть,
меняется окружение: юбка-дроссель на стенках, бортик по краю верхней грани, диск больше грани, подъём антенны,
вертикальный диполь. Только ДН (K_стU в TD у зазоров 0,3 мм неточен)."""
import json
import sys

sys.path.insert(0, r"C:\WORK\cube_ant")
import cubelib as L

A = 150.0
BASE = json.load(open(r"C:\WORK\cube_ant\fdretune\P_FS_c3.json", encoding="utf-8"))
BASE.update(dry=0, gpu=1, keep=0, mesh="std", pics=0)
for k in [k for k in BASE if k.startswith("_") or k.startswith("x_")]:
    BASE.pop(k)


def P(**kw):
    p = json.loads(json.dumps(BASE))
    p.update(kw)
    return p


def collar(D, g=10.0, t=1.0, flange=1, w=20.0, zf=0.0, tf=1.0, mat="PEC", top=None):
    """Юбка: четыре стенки на расстоянии g от граней куба, от z = top (по умолч. верх фланца) вниз до −D;
    фланец (кольцо) поверх края верхней грани шириной w внутрь, z от zf до zf + tf (zf = 0: касание = гальваника)."""
    o = A + g          # внутренняя поверхность стенок юбки
    zt = zf + tf if top is None else top
    xb = []
    for s in (-1, 1):
        xb.append({"brick": [s * o, s * (o + t), -(o + t), o + t, -D, zt], "g": "col", "mat": mat})
        xb.append({"brick": [-(o + t), o + t, s * o, s * (o + t), -D, zt], "g": "col", "mat": mat})
    if flange:
        xb.append({"brick": [-(o + t), o + t, -(o + t), o + t, zf, zf + tf], "g": "col", "mat": mat})
        xb.append({"brick": [-(A - w), A - w, -(A - w), A - w, zf - 0.01, zf + tf + 0.01], "g": "col", "cut": 1})
    return xb


def rim(h, t=1.0, inset=0.0, zf=0.0):
    """Бортик вверх по краю верхней грани высотой h (от zf), стенка t, отступ inset внутрь от ребра."""
    o = A - inset
    xb = []
    for s in (-1, 1):
        xb.append({"brick": [s * (o - t), s * o, -o, o, zf, zf + h], "g": "rim"})
        xb.append({"brick": [-o, o, s * (o - t), s * o, zf, zf + h], "g": "rim"})
    return xb


def disk(a, zf=0.0, tf=1.0):
    return [{"brick": [-a / 2, a / 2, -a / 2, a / 2, zf, zf + tf], "g": "dsk"}]


JOBS = []
JOBS.append(["C24A_base", P()])
for D in (40, 60, 80, 100):
    JOBS.append(["C24A_col_D%d" % D, P(xb=collar(D))])
for g in (5, 20):
    JOBS.append(["C24A_col_D80_g%d" % g, P(xb=collar(80, g=g))])
JOBS.append(["C24A_col_D80_open", P(xb=collar(80, flange=0, top=1.0))])
for h in (20, 40, 80):
    JOBS.append(["C24A_rim_h%d" % h, P(xb=rim(h))])
for a in (400, 470):
    JOBS.append(["C24A_disk_%d" % a, P(xb=disk(a))])
for ga in (40, 80, 150):
    JOBS.append(["C24A_lift_%d" % ga, P(g_air=float(ga))])

# вертикальный диполь B8 над кубом (без антенны FS_c3): нижнее плечо толстое (r 10), верхнее r 1,5, зазор питания 1 мм
for hc in (90, 130):
    p = P(cu=[], sheets=[], slabs=[], pins=[{"x": 0, "y": 0, "h1": hc - 80.0, "h2": hc - 0.5, "r": 10.0},
                                            {"x": 0, "y": 0, "h1": hc + 0.5, "h2": hc + 76.0, "r": 1.5}],
          feed="gap", gap=[[0, 0, hc - 0.5], [0, 0, hc + 0.5]], hf=10.0)
    JOBS.append(["C24A_dip_hc%d" % hc, p])

if __name__ == "__main__":
    for t, p in JOBS:
        L.prepare(p)
    L.enqueue("c24/q24.json", JOBS)
    print(len(JOBS), "вариантов поставлено")
