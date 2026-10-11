# -*- coding: utf-8 -*-
"""Сверка готовых Gerber/Excellon пакета с моделью CST (производственная модель).
Медь: runs/geomcheck_prod/report.json (STL тел меди из проекта пакета, check_geom.py), отверстия: runs/<main>/info.json
(габариты тел CST: штырь, винты стоек, переходы SMA). Gerber разбирается обратно (gerber50.parse_gerber).
  check(gdir, main_tag, BX, BY) -> (текст отчёта, dict итогов)"""
import json
import sys
from pathlib import Path

sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L
import geom50
import gerber50 as GB


def _bbox(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return [min(xs), max(xs), min(ys), max(ys)]


def _drill(path):
    txt = Path(path).read_text().splitlines()
    tools = {ln.split("C")[0]: float(ln.split("C")[1]) for ln in txt if ln.startswith("T") and "C" in ln}
    cur, out = None, []
    for ln in txt:
        if ln in tools:
            cur = tools[ln]
        elif ln.startswith("X") and cur:
            out.append((float(ln[1:ln.index("Y")]), float(ln[ln.index("Y") + 1:]), cur))
    return out


def check(gdir, main_tag, BX, BY):
    gdir = Path(gdir)
    ox, oy = BX / 2, BY / 2
    rep = json.load(open(L.RUNS / "geomcheck_prod" / "report.json", encoding="utf-8"))
    inf = json.load(open(L.RUNS / main_tag / "info.json", encoding="utf-8"))["shapes"]
    lines, res = [], {}

    def ops(key, lay):
        o = GB.parse_gerber(gdir / key / ("%s_%s" % (key, lay)))
        return [(p, k, ([(x - ox, y - oy) for x, y in g] if k == "poly" else (g[0] - ox, g[1] - oy, g[2]))) for p, k, g in o]

    # --- патч (плата Б, верх)
    oB = ops("B_PATCH", "Top.gtl")
    dark = [g for p, k, g in oB if p == "D" and k == "poly"]
    clear = [g for p, k, g in oB if p == "C" and k == "poly"]
    aG = sum(abs(geom50.area(g)) for g in dark) - sum(abs(geom50.area(g)) for g in clear)
    aC = rep["solid2"]["area_cst"]
    dbb = max(abs(a - b) for a, b in zip(_bbox(dark[0]), rep["solid2"]["bbox"]))
    res["patch"] = dict(area_gerber=aG, area_cst=aC, bbox_diff=dbb)
    lines.append("Патч (B_PATCH_Top): площадь меди по Gerber %.3f мм2, по модели CST %.3f мм2 (разница %.3f); габарит патча "
                 "расходится на %.4f мм" % (aG, aC, aG - aC, dbb))
    # щели: каждая вершина Gerber против полигонов geom (которые сверены с STL CST по площади и центрам треугольников)
    lines.append("   Щели: %d контура по %s вершин; треугольники меди CST вне контуров патча/внутри щелей: %d" %
                 (len(clear), "/".join(str(len(c)) for c in clear), rep["solid2"]["centroids_outside"]))
    # --- плата А, верх
    oA = ops("A_FEED", "Top.gtl")
    dA = [g for p, k, g in oA if p == "D" and k == "poly"]
    worst = 0.0
    for nm, lab, note in (("solid9", "линия 50 Ом", " (кроме торца: в Gerber линия начинается в 0,25 мм от края - намеренно)"),
                          ("solid8", "трансформатор", ""), ("smapadR", "площадка SMA правая", ""), ("smapadL", "площадка SMA левая", "")):
        if nm not in rep or not isinstance(rep[nm], dict):
            lines.append("   %s: нет в модели" % lab); continue
        cb = rep[nm]["bbox"]
        best = min(dA, key=lambda g: sum(abs(a - b) for a, b in zip(_bbox(g), cb)))
        gb = _bbox(best)
        d = [abs(a - b) for a, b in zip(gb, cb)]
        if nm == "solid9":
            dd = max(d[0], d[1], d[3]); res["line_edge"] = gb[2] - cb[2]
        else:
            dd = max(d)
        worst = max(worst, dd)
        lines.append("   %s: x %.3f...%.3f, y %.3f...%.3f; расхождение с телом CST %.4f мм%s"
                     % (lab, gb[0], gb[1], gb[2], gb[3], dd, note))
    res["A_top_worst"] = worst
    pads = [g for p, k, g in oA if k == "circ"]
    c10 = rep.get("solid10", {})
    if pads and isinstance(c10, dict):
        lines.append("   площадка штыря: Gerber D%.3f в (%.3f; %.3f), CST D%.3f" % (pads[0][2], pads[0][0], pads[0][1], c10["bbox"][1] - c10["bbox"][0]))
    # --- плата А, низ (земля)
    oG = ops("A_FEED", "Bot.gbl")
    gd = [g for p, k, g in oG if p == "D" and k == "poly"]
    gc = [g for p, k, g in oG if p == "C" and k == "circ"]
    import math
    aGnd = sum(abs(geom50.area(g)) for g in gd) - sum(math.pi * (c[2] / 2) ** 2 for c in gc)
    edge_strip = BX * BY - (BX - 2 * geom50.EDGE) * (BY - 2 * geom50.EDGE)
    res["gnd"] = dict(area_gerber=aGnd, area_cst=rep["solid3"]["area_cst"], edge_strip=edge_strip)
    lines.append("Земля (A_FEED_Bot): площадь по Gerber %.2f мм2, по модели %.2f мм2; разница %.2f = полоса отступа 0,3 от контура "
                 "(%.2f мм2) %+.2f (огранка окружностей вырезов в STL CST)" % (aGnd, rep["solid3"]["area_cst"], rep["solid3"]["area_cst"] - aGnd, edge_strip,
                                        rep["solid3"]["area_cst"] - aGnd - edge_strip))
    lines.append("   вырезы в земле: " + ", ".join("D%.2f (%.1f; %.1f)" % (c[2], c[0], c[1]) for c in gc))
    # --- отверстия
    holes = []
    for key in ("A_FEED", "B_PATCH"):
        for fn in ("PTH", "NPTH"):
            p = gdir / key / ("%s_%s.drl" % (key, fn))
            if p.exists():
                holes += [(key, fn, x - ox, y - oy, d) for x, y, d in _drill(p)]

    def body_c(n):
        b = inf[n]["bb"]
        return (b[0] + b[1]) / 2, (b[2] + b[3]) / 2, b[1] - b[0]
    cmp_ = []
    pin = body_c("component1:solid4")
    shanks = [body_c(n) for n in inf if n.startswith("standoffs:shankA")]
    vias = [body_c(n) for n in inf if "smavia" in n]
    for key, fn, x, y, d in holes:
        if d < 1.0:
            ref = min(vias, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2); lab = "переход SMA"
        elif d < 2.0:
            ref = pin; lab = "штырь"
        else:
            ref = min(shanks, key=lambda c: (c[0] - x) ** 2 + (c[1] - y) ** 2); lab = "стойка"
        cmp_.append((key, fn, lab, x, y, d, ref, math.hypot(ref[0] - x, ref[1] - y)))
    wpos = max(c[7] for c in cmp_)
    res["holes_pos_worst"] = wpos
    lines.append("Отверстия (%d шт. в двух платах): наибольшее смещение центра от тела CST %.4f мм" % (len(cmp_), wpos))
    for lab in ("штырь", "стойка", "переход SMA"):
        cc = [c for c in cmp_ if c[2] == lab]
        if cc:
            lines.append("   %-12s Excellon D%.2f (%s), в модели CST тело D%.3f" % (lab, cc[0][5], cc[0][1], cc[0][6][2]))
    import re
    return re.sub(r"(\d)\.(\d)", r"\1,\2", "\n".join(lines)), res


if __name__ == "__main__":
    t, r = check(sys.argv[1], sys.argv[2], 35.0, 35.0)
    print(t)
