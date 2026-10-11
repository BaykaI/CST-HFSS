# -*- coding: utf-8 -*-
"""Перенос тройника с центра 14,0 на 14,3 ГГц по электродинамическому подобию.

Чистое подобие: все размеры * 14,0/14,3 = 0,979. Но волновод 16x8 и куб 35
зафиксированы, а длина волны в волноводе меняется в 27,75/28,82 = 0,963 раза.
Поэтому пробую масштаб внутренних элементов k около 0,979 и вариант
«длины вдоль распространения * 0,963, поперечные * 0,979».

Элементы, привязанные к стенкам основного волновода (секция от x = 0, пол y0),
остаются привязанными; масштабируются их размеры. Высоты штыря и бруска
масштабируются от пола секции.
Полоса 13,9-14,7 ГГц (та же ширина 800 МГц)."""
import sys
from pathlib import Path
sys.path.insert(0, r"C:\WORK\tee5")
import t5

BEST = dict(xV=14.884, yV=6.527, zV=34.4, xV2=4.016, zV2=18.633, yV3=7.877, zV3=9.312,
            r1=1.524, h1=2.779, x1=13.638, x2=2.622, z2=6.933, h2=14.496, hs=0.908, ls=3.851)
LENGTHS = ("zV", "xV2", "ls", "yV3")          # вдоль распространения в своих плечах


def scaled(k_trans, k_len=None):
    k_len = k_trans if k_len is None else k_len
    p = {}
    for n, v in BEST.items():
        if n in ("h1", "h2"):
            continue
        p[n] = round(v * (k_len if n in LENGTHS else k_trans), 4)
    y0_old = (8 - BEST["yV"]) / 2
    y0_new = (8 - p["yV"]) / 2
    p["h1"] = round(y0_new + (BEST["h1"] - y0_old) * k_trans, 4)
    p["h2"] = round(y0_new + (BEST["h2"] - y0_old) * k_trans, 4)
    return p


t5.SRC = Path(r"C:\WORK\tee5\tee5_final.cst")
t5.MESH_STEPS = 20
t5.BAND = (13.9, 14.7)
t5.BASE = dict(Lg=10, xV3="xV", f_min=13.3, f_max=15.3)

CASES = [("k1.000", scaled(1.0))]
for k in (0.985, 0.979, 0.972, 0.965):
    CASES.append(("k%.3f" % k, scaled(k)))
CASES.append(("len0.963_tr0.979", scaled(0.979, 0.963)))

if __name__ == "__main__":
    t5.run(CASES, "f143", "f1")
