# -*- coding: utf-8 -*-
"""Четыре излучателя ФАР Ka 34 ГГц (reshetca2): гильзовый Г, гильзовый подстроенный ГП, тонкий Т, тонкий укороченный ТУ - определения для пакетов «Антенны в продакшн».
Геометрия - из спецификаций расчёта (specs/pk_*.json, те же, что в табл. I статьи): плита с каналом, стержень ABS.
Обозначения КД - блок 341–359 семейства reshetca2 (C:\\WORK\\gostlib\\ПРАВИЛА_КД.md)."""
import json
from pathlib import Path

BASE = Path(r"C:\WORK\reshetca2")
OUT = BASE / "pkg" / "out"
RAD = {
    "orig": dict(key="orig", short="гильзовый", code="Г", spec="pk_orig", d=8.0, sleeve=True,
                 name="Излучатель_стержень_ABS_ФАР_Ka_гильзовый_Г_33-35ГГц_34ГГц",
                 d_ant="МГТУ.468577.341", d_rod="МГТУ.715111.342",
                 used="базовая решётка A0 статьи (крест 20, шаг 8 мм)",
                 descr="гильзовый излучатель (Г): стержень в гнезде ⌀7,2 плиты, конус ⌀7,2→⌀1 длиной 28 мм; согласован как одиночная антенна в отдельной гильзе"),
    "E1": dict(key="E1", short="гильзовый подстроенный", code="ГП", spec="pk_E1", d=8.0, sleeve=True,
               name="Излучатель_стержень_ABS_ФАР_Ka_гильзовый_подстроенный_ГП_33-35ГГц_34ГГц",
               d_ant="МГТУ.468577.343", d_rod="МГТУ.715111.344",
               used="группа A статьи (шаг 8 мм)",
               descr="гильзовый подстроенный излучатель (ГП): конструкция гильзового, три размера подобраны на плите по минимуму КСВН в полосе 33–35 ГГц"),
    "S": dict(key="S", short="тонкий", code="Т", spec="pk_S", d=6.5, sleeve=False,
              name="Излучатель_стержень_ABS_ФАР_Ka_тонкий_Т_33-35ГГц_34ГГц",
              d_ant="МГТУ.468577.345", d_rod="МГТУ.715111.346",
              used="группы B (шаг 6,5 мм) и C (шаг 8 мм) статьи",
              descr="тонкий излучатель (Т): стержень ⌀5,8 прямо в канале плиты, внутренний конус 24 мм"),
    "S16": dict(key="S16", short="тонкий укороченный", code="ТУ", spec="pk_S16", d=6.5, sleeve=False,
                name="Излучатель_стержень_ABS_ФАР_Ka_тонкий_укороченный_ТУ_33-35ГГц_34ГГц",
                d_ant="МГТУ.468577.347", d_rod="МГТУ.715111.348",
                used="группы B′ (шаг 6,5 мм) и C′ (шаг 8 мм) статьи",
                descr="тонкий укороченный излучатель (ТУ): тонкий с наружным конусом 16 мм (вершина ⌀2)"),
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
