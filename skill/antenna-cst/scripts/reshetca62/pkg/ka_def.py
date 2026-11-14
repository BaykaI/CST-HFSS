# -*- coding: utf-8 -*-
"""Излучатели ФАР Ka 34 ГГц под волновод ⌀6,2 (reshetca62): тонкий Т и тонкий укороченный ТУ - определения для пакетов «Антенны в продакшн».
Геометрия - из спецификаций расчёта (specs/pk_*.json, те же, что в табл. I статьи): плита с каналом, стержень ABS.
Обозначения КД - блок 341–359 семейства reshetca62 (C:\\WORK\\gostlib\\ПРАВИЛА_КД.md)."""
import json
from pathlib import Path

BASE = Path(r"C:\WORK\reshetca62")
OUT = BASE / "pkg" / "out"
RAD = {
    "S": dict(key="S", short="тонкий под волновод ⌀6,2", code="Т", spec="pk_S", d=8.0, sleeve=False,
              name="Излучатель_стержень_ABS_ФАР_Ka_тонкий_Т_волновод6,2_33-35ГГц_34ГГц",
              d_ant="МГТУ.468577.349", d_rod="МГТУ.715111.350",
              used="группы C (шаг 8 мм) и B (шаг 6,5 мм) статьи, редакция с волноводом ⌀6,2",
              descr="тонкий излучатель (Т) под волновод ⌀6,2: в канале стержень ⌀6,2 с внутренним конусом 24 мм, у торца плиты уступ до ⌀5,8, наружный конус 28 мм до ⌀1"),
    "S16": dict(key="S16", short="тонкий укороченный под волновод ⌀6,2", code="ТУ", spec="pk_S16", d=8.0, sleeve=False,
                name="Излучатель_стержень_ABS_ФАР_Ka_тонкий_укороченный_ТУ_волновод6,2_33-35ГГц_34ГГц",
                d_ant="МГТУ.468577.351", d_rod="МГТУ.715111.352",
                used="группы C′ (шаг 8 мм) и B′ (шаг 6,5 мм) статьи, редакция с волноводом ⌀6,2",
                descr="тонкий укороченный излучатель (ТУ) под волновод ⌀6,2: как Т, наружный конус 16 мм до ⌀2"),
}


def geom(key):
    """-> dict: prof [(s, r)] от нижнего конца стержня, zb (z нижнего конца), plate T, Rc (канал), Rp/zp (гнездо или None),
    elem (из спецификации), d (шаг, мм), ztop (z вершины), z0 (z торца плиты = 0)."""
    sp = json.load(open(BASE / "specs" / (RAD[key]["spec"] + ".json"), encoding="utf-8"))
    el = sp["elem"]
    segs = el["diel"]
    zb = min(s[3] for s in segs)
    prof = []
    for kind, r1, r2, z1, z2 in segs:
        a, b = (r1, r1) if kind == "cyl" else (r1, r2)
        for p in ((round(z1 - zb, 4), round(a, 4)), (round(z2 - zb, 4), round(b, 4))):
            if not prof or prof[-1] != p:
                prof.append(p)
    G = el["guide"]
    T = -G[0][1]
    Rc = G[0][0]
    Rp, zp = (G[1][0], G[1][1]) if len(G) > 1 else (None, None)
    return dict(prof=prof, zb=zb, T=T, Rc=Rc, Rp=Rp, zp=zp, elem=el, d=RAD[key]["d"], ztop=max(s[4] for s in segs), spec=sp)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for k in RAD:
        g = geom(k)
        print(k, "zb %.3f ztop %.3f T %.1f Rc %.2f гнездо" % (g["zb"], g["ztop"], g["T"], g["Rc"]), g["Rp"], g["zp"], "\n   prof", g["prof"])
