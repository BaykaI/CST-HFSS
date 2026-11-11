# -*- coding: utf-8 -*-
"""Булева проверка сборки (CadQuery): попарные пересечения всех деталей и воздушные полости внутри огибающей вкладыша
(блок -15...15 × -80...22,8 × -8...8 и стакан до z ±13,5) и в зоне языка/кантов (y 22,8...106).
python check_asm.py -> печать + pkg/check_asm.txt"""
import itertools
import sys
from pathlib import Path

import cadquery as cq

sys.stdout.reconfigure(encoding="utf-8")
STEP = Path(__file__).parent / "step"
NAMES = ["p1_lapa_prav", "p2_lapa_lev", "p3_trubka", "p5_korpus", "p6_kryshka", "p7_kant_prav", "p7_kant_lev",
         "p10_polukhomut", "p13_plenka_hs", "p17_razem_N", "p4_core", "p4_pe", "p4_braid_asm", "p4_jacket", "p9_vint",
         "p9c_vint_flanec"]
S = {n: cq.importers.importStep(str(STEP / (n + ".step"))).val() for n in NAMES}
out = []


def bb(s):
    b = s.BoundingBox()
    return "x %.2f..%.2f y %.2f..%.2f z %.2f..%.2f" % (b.xmin, b.xmax, b.ymin, b.ymax, b.zmin, b.zmax)


MULTI = ("p9_vint", "p9c_vint_flanec")
out.append("ЧИСЛО ТЕЛ В STEP (детали - по 1, наборы крепежа - по числу винтов):")
for n in NAMES:
    k = len(S[n].Solids())
    out.append("  %-16s %d%s" % (n, k, "" if (k == 1 or n in MULTI) else "   ОШИБКА: должно быть 1"))
cut_sec = S["p3_trubka"].intersect(cq.Solid.makeBox(20, 0.02, 20, cq.Vector(-10, -3.02, -10)))
out.append("Срез трубки у торца (y = -3,01): полоса от x = %.3f (по чертежу 2,7)" % cut_sec.BoundingBox().xmin)


def inter(a, b):
    ba, bb_ = a.BoundingBox(), b.BoundingBox()
    if ba.xmax < bb_.xmin or bb_.xmax < ba.xmin or ba.ymax < bb_.ymin or bb_.ymax < ba.ymin or \
            ba.zmax < bb_.zmin or bb_.zmax < ba.zmin:
        return 0.0
    return a.intersect(b).Volume()


out.append("ПРОВЕРКА СДВИГОМ ПО НАПРАВЛЕНИЮ СБОРКИ (мм³ пересечения, должно быть 0):")
UNIT = ["p1_lapa_prav", "p2_lapa_lev", "p3_trubka", "p7_kant_prav", "p7_kant_lev", "p10_polukhomut", "p13_plenka_hs",
        "p17_razem_N", "p4_core", "p4_pe", "p4_braid_asm", "p4_jacket"]
for d in (0.1, 0.5, 1.0, 2.0, 5.0, 10.0):
    lid = S["p6_kryshka"].translate(cq.Vector(0, 0, d))
    v1 = sum(inter(lid, S[n]) for n in NAMES if n not in ("p6_kryshka", "p9_vint", "p9c_vint_flanec"))   # винты - после
    v2 = sum(inter(S[n].translate(cq.Vector(0, 0, d)), S["p5_korpus"]) for n in UNIT)
    out.append("  dz = %4.1f мм: крышка вверх (без винтов) %.3f; паяный узел с кабелем, розеткой и кантами из корпуса вверх %.3f"
               % (d, v1, v2))
out.append("ПОПАРНЫЕ ПЕРЕСЕЧЕНИЯ (мм³, показаны > 0,001):")
tot = 0.0
for a, b in itertools.combinations(NAMES, 2):
    ba, bb_ = S[a].BoundingBox(), S[b].BoundingBox()
    if ba.xmax < bb_.xmin or bb_.xmax < ba.xmin or ba.ymax < bb_.ymin or bb_.ymax < ba.ymin or \
            ba.zmax < bb_.zmin or bb_.zmax < ba.zmin:
        continue
    v = S[a].intersect(S[b]).Volume()
    if v > 1e-3:
        out.append("  %-16s / %-16s %8.3f  %s" % (a, b, v, bb(S[a].intersect(S[b]))))
        tot += v
out.append("  сумма: %.3f мм³" % tot)
env = cq.Solid.makeBox(30, 102.8, 16, cq.Vector(-15, -80, -8)).fuse(
    cq.Solid.makeBox(30, 30, 27, cq.Vector(-15, -80, -13.5)))
voids = env
order = ["p5_korpus", "p6_kryshka"] + [n for n in NAMES if n not in ("p5_korpus", "p6_kryshka")]
acc = 0.0
for n in order:
    vi = env.intersect(S[n]).Volume()
    acc += vi
    voids = voids.cut(S[n])
out.append("Баланс объёмов: огибающая %.1f, детали внутри %.1f, полости %.3f мм³" % (env.Volume(), acc,
                                                                                    env.Volume() - acc))
out.append("ПОЛОСТИ ВНУТРИ ОГИБАЮЩЕЙ ВКЛАДЫША (мм³, > 0,01):")
vs = sorted(((s.Volume(), s) for s in voids.Solids()), key=lambda t: -t[0])
for v, s in vs:
    if v > 0.01:
        occ = sum(s.intersect(S[n]).Volume() for n in NAMES)
        note = "  (сбой булевой операции: внутри деталь, %.1f мм³, в баланс не входит)" % occ if occ > 0.5 * v else ""
        out.append("  %8.3f  %s%s" % (v, bb(s), note))
out.append("  всего: %.3f мм³ в %d телах" % (sum(v for v, s in vs), len(vs)))
txt = "\n".join(out)
print(txt)
(Path(__file__).parent / "check_asm.txt").write_text(txt + "\n", encoding="utf-8")
