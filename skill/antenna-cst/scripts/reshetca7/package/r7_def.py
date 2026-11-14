# -*- coding: utf-8 -*-
"""Пять излучателей ФАР Ka 34 ГГц проекта reshetca7 (ε 2,4; волновод ⌀6,2 в трубке ⌀7; пластина 30×30×2) - определения пакетов.
Геометрия - из спецификаций расчёта C:\\WORK\\reshetca7\\specs\\<имя>.json (elem.diel - сегменты тела вращения, как opt_rad.elem).
Обозначения КД - блок 401–419 семейства reshetca7 (C:\\WORK\\gostlib\\ПРАВИЛА_КД.md)."""
import json
from pathlib import Path

BASE = Path(r"C:\WORK\reshetca7")
PK = BASE / "package"
OUT = PK / "out"
RG, WALL, ZF, TP, PS = 3.1, 0.4, -34.0, 2.0, 30.0       # радиус волновода, стенка трубки, порт, пластина, размер пластины
TAIL = "волновод6,2-трубка7_33-35ГГц_34ГГц"
RAD = {
    "short": dict(spec="r_short_027", short="укороченный конусный", code="УК", d_ant="МГТУ.468577.401", d_rod="МГТУ.715111.402",
                  descr="внутренний конус в волноводе, цилиндр ⌀6,2 с выступом над пластиной, наружный конус 16 мм до ⌀2"),
    "cone": dict(spec="r_cone_040", short="конусный", code="К", d_ant="МГТУ.468577.403", d_rod="МГТУ.715111.404",
                 descr="внутренний конус в волноводе, цилиндр ⌀6,2 с выступом над пластиной, наружный конус ~25 мм до ⌀1"),
    "stepcone": dict(spec="r_stepcone_024", short="ступенчато-конусный", code="СК", d_ant="МГТУ.468577.405", d_rod="МГТУ.715111.406",
                     descr="ступень-трансформатор ⌀2,69 в волноводе вместо внутреннего конуса, цилиндр ⌀6,2, наружный конус ~30 мм до ⌀1"),
    "prof3": dict(spec="r_prof3_015", short="профилированный длинный", code="ПД", d_ant="МГТУ.468577.407", d_rod="МГТУ.715111.408",
                  descr="внутренний конус в волноводе, цилиндр ⌀6,2 до плоскости пластины, пологий конус ⌀6,2→⌀3,4 и концевой конус до ⌀0,8; "
                        "этот вариант стоит в решётках проекта"),
    "dome": dict(spec="r_dome_044", short="короткий с полуэллипсоидной головкой", code="КГ", d_ant="МГТУ.468577.409", d_rod="МГТУ.715111.410",
                 descr="внутренний конус в волноводе, цилиндр ⌀6,2 с выступом над пластиной, головка - полуэллипсоид ⌀6,2"),
}
for k, r in RAD.items():
    r["key"] = k
    r["name"] = "Излучатель_стержень_ε2,4_ФАР_Ka_%s_%s" % (r["short"].replace(" ", "_"), TAIL)


def geom(key):
    """-> prof [(s, r)] от нижнего конца стержня (все вершины сегментов), br - сечения рёбер/размеров (у головки - только
    начало и вершина), zb/ztop (z концов, z = 0 - верх пластины), zc - верх цилиндра ⌀6,2, head (полуэллипсоид: s0, h) или None."""
    sp = json.load(open(BASE / "specs" / (RAD[key]["spec"] + ".json"), encoding="utf-8"))
    segs = sp["elem"]["diel"]
    zb = min(s[3] for s in segs)
    prof = []
    for kind, r1, r2, z1, z2 in segs:
        a, b = (r1, r1) if kind == "cyl" else (r1, r2)
        for p in ((round(z1 - zb, 4), round(a, 4)), (round(z2 - zb, 4), round(b, 4))):
            if not prof or prof[-1] != p:
                prof.append(p)
    main = [s for s in segs if s[0] == "cyl" and abs(s[1] - RG) < 1e-6][0]
    zc = main[4]
    head = None
    if key == "dome":
        head = (round(zc - zb, 4), round(max(s[4] for s in segs) - zc, 4))
    br = []
    for s, _ in prof:
        if head and head[0] + 1e-6 < s < prof[-1][0] - 1e-6:
            continue
        if not br or abs(s - br[-1]) > 1e-6:
            br.append(s)
    return dict(prof=prof, br=br, zb=zb, ztop=max(s[4] for s in segs), zc=zc, sc=(main[3] - zb, main[4] - zb), head=head, spec=sp)


if __name__ == "__main__":
    import sys
    sys.stdout.reconfigure(encoding="utf-8")
    for k in RAD:
        g = geom(k)
        print(k, RAD[k]["name"], "\n  zb %.3f ztop %.3f zc %.3f br" % (g["zb"], g["ztop"], g["zc"]), [round(b, 3) for b in g["br"]], g["head"])
