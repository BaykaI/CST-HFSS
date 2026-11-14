# -*- coding: utf-8 -*-
"""Пакеты излучателей ФАР (диэлектрический стержень на Е-рупоре волновода 10×5 ε 2,55 с ёмкостной диафрагмой).
  python make_rad.py rect | tri"""
import json
import sys

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages

import pkgcore as pc
from pkgcore import dl, fm, ru

CFG = {
    "rect": dict(name="Излучатель_стержень_сетка12x10_Rexolite_13.6-15ГГц_14.3ГГц", tag="rad_rect", run="rad_rect_run",
                 code="МГТУ.468577.135", lattice="прямоугольная 12×10 мм", use="крест 48 (пакет ФАР_крест48_...)",
                 scan="±30° (E, H, диагональ)", groups_e=[("0,0", "0°"), ("20,90", "20° E (φ 90°)"), ("30,90", "30° E (φ 90°)")],
                 groups_h=[("0,0", "0°"), ("20,0", "20° H (φ 0°)"), ("30,0", "30° H (φ 0°)"), ("15,45", "15° D (φ 45°)"),
                           ("30,45", "30° D (φ 45°)")]),
    "tri": dict(name="Излучатель_стержень_треуг-сетка11x9_±45°_Rexolite_13.6-15ГГц_14.3ГГц", tag="rad_tri", run="rad_tri_run",
                code="МГТУ.468577.136", lattice="треугольная: шаг в ряду 11 мм, ряды через 9 мм со сдвигом 5,5 мм",
                use="решётки с сектором ±45° (треугольный крест — не досчитан)", scan="±45° (все плоскости)",
                groups_e=[("0,0", "0°"), ("30,90", "30° φ 90°"), ("45,90", "45° φ 90°"), ("45,60", "45° φ 60°")],
                groups_h=[("0,0", "0°"), ("30,0", "30° φ 0°"), ("45,0", "45° φ 0°"), ("30,45", "30° φ 45°"), ("45,45", "45° φ 45°"),
                          ("45,30", "45° φ 30°")]),
}
C = CFG[sys.argv[1]]
TAG = C["tag"]
K = pc.Pkg(C["name"])
NAME = C["name"]
info = json.load(open(pc.WORK / (TAG + "_exp") / "info.json", encoding="utf-8"))
P = {k: v["val"] for k, v in info["params"].items()}
a, b, bap, dx, dy = P["a"], P["b"], P["bap"], P["dx"], P["dy"]
rb, rt, Lr, Lc, Lfl, Lw, hi, zi, ti = P["rb"], P["rt"], P["Lr"], P["Lc"], P["Lfl"], P["Lw"], P["hi"], P["zi"], P["ti"]
H = Lc + Lr
R = json.load(open(pc.WORK / (C["run"] + "_s11.json")))["res"]

# ================================================================ 01
K.step_stl(TAG, {"assembly": "Ячейка_сборка", "metal": "Металл_ячейки_(плита_и_диафрагма)", "fill": "Вставка_рупор_e2.55",
                 "rods": "Стержень_e2.55"})
K.readme("01_STEP_STL", f"""
Одна ячейка решётки ({C['lattice']}), мм. Ось Z — ось излучателя, z = 0 — плоскость раскрыва (лицевая поверхность плиты),
плита z = −{fm(Lw)} … 0. Металл_ячейки — участок плиты {fm(dx)}×{fm(dy)} с каналом: волновод 10×5 (z −{fm(Lw)} … −{fm(Lfl)}),
Е-рупор 10×5 → 10×{fm(bap)} (z −{fm(Lfl)} … 0) и ёмкостная диафрагма (2 выступа {fm(hi)} мм толщиной {fm(ti)} на широких стенках,
z = −{fm(zi)}). Вставка_рупор — заполнение канала ε 2,55 с пазами под диафрагму. Стержень — цилиндр ⌀{fm(2 * rb)}×{fm(Lc)} + конус
⌀{fm(2 * rb)} → ⌀{fm(2 * rt)} длиной {fm(Lr)} (тот же материал; вставку и стержень можно точить одной деталью).
Плита решётки = массив ячеек (см. пакет решётки).""")

# ================================================================ 02
n = K.cst(pc.WORK / (C["run"] + ".cst"), "Ячейка_" + sys.argv[1], TAG,
          ["Rod radiator unit cell (infinite array, Floquet), 14.3 GHz: 10x5 guide eps 2.55 -> E-flare -> iris -> rod",
           "Run in CST 2024: new empty MWS project, Macros -> Run; set th_s/ph_s (scan), Frequency Domain solver.",
           "Lattice: " + ("rect dx x dy" if sys.argv[1] == "rect" else "triangular (skewed unit cell, rows shifted dx/2)")])
K.readme("02_CST", f"""
Ячейка_{sys.argv[1]}.cst — CST Studio Suite 2024, ячейка бесконечной решётки (граница unit cell, порты Флоке сверху, волноводный
порт H10 внизу), частотная область 13–15,6 ГГц. В результатах — прогоны по углам сканирования (параметры th_s, ph_s):
{', '.join('(' + k.replace(',', '°; ') + '°)' for k in R)}. Итоговые размеры — параметры проекта.
{'Примечание: в проекте остались параметры второй диафрагмы hi2 = 0,02 мм (практически отсутствует, в STEP не включена).' if 'hi2' in P else ''}
Ячейка_{sys.argv[1]}_CST2024.bas — макрос для CST 2024 ({n} пунктов истории + все параметры): New Project -> Macros -> Run ->
задать th_s/ph_s -> Start (FD).""")

# ================================================================ 03 (ЕСКД: draw_rad.py)
import draw_rodarr as DR  # noqa: E402
import draw_rad  # noqa: E402
DR.save_all(draw_rad.sheets_rad(K.root, P, sys.argv[1]), K.d["03_Чертежи"], "Чертежи_излучатель_%s.pdf" % sys.argv[1],
            log=K.log.append)
K.readme("03_Чертежи", DR.readme_text("rad_" + sys.argv[1], C["name"]))
import ezdxf  # noqa: E402
doc = ezdxf.new("R2010")
for lay, (g, axis, uv) in {"METALL": ("metal", 0, (1, 2)), "VSTAVKA": ("fill", 0, (1, 2)), "STERZHEN": ("rods", 0, (1, 2))}.items():
    doc.layers.add(lay)
    for L in pc.section(TAG, g, axis, 0.0, uv):
        doc.modelspace().add_lwpolyline([tuple(p) for p in L], close=True, dxfattribs={"layer": lay})
doc.saveas(str(K.d["03_Чертежи"] / "Ячейка_разрез_x0_1-1.dxf"))

# ================================================================ 04
def curve(key):
    v = R[key]
    f = np.array(v["f"])
    return f, pc.vswr(np.array([complex(*z) for z in v["s11"]]))


cols = ["#1f5fbf", "#2e9e5b", "#c0392b", "#e67e22", "#8e44ad", "#16a085"]
for grp, fn, ttl in ((C["groups_h"], "КСВН_H_и_диагональ.png", "H-плоскость и диагональные плоскости"),
                     (C["groups_e"], "КСВН_E.png", "E-плоскость")):
    cs = []
    for (key, lab), c in zip(grp, cols):
        if key in R:
            f, v = curve(key)
            bd = (f >= 13.585) & (f <= 15.015)
            cs.append((f, v, "%s: макс. %s" % (lab, fm(v[bd].max(), 2)), c, 2.0 if key == "0,0" else 1.3))
    pc.plot_vswr(cs, K.d["04_Характеристики"] / fn, "Активный КСВН в бесконечной решётке (%s), сетка %s — CST" % (ttl, C["lattice"].split(":")[0]),
                 ylim=2.0 if sys.argv[1] == "tri" else 1.8)
K.img(TAG, [("img_persp.png", "Модель_перспектива.png"), ("img_cut.png", "Модель_разрез.png"), ("img_front.png", "Модель_спереди.png")])
tab = []
for key in R:
    f, v = curve(key)
    bd = (f >= 13.585) & (f <= 15.015)
    th, ph = key.split(",")
    mins = [x for x, _ in pc.minima(f, v) if 13.6 <= x <= 15.0]
    tab.append("  θ %s°, φ %s°: КСВН макс. %s; на 14,3 ГГц %s; минимумы в полосе: %s" % (
        th, ph, fm(v[bd].max(), 2), fm(np.interp(14.3, f, v), 2), ", ".join(fm(x, 2) for x in mins) or "—"))
f0, v0 = curve("0,0")
bd = (f0 >= 13.585) & (f0 <= 15.015)
K.passport(f"""
ПАСПОРТ
Излучатель ФАР: диэлектрический стержень на Е-рупоре волновода 10×5 мм с заполнением ε 2,55 и ёмкостной диафрагмой.
Сетка {C['lattice']}; сектор сканирования {C['scan']}. Диапазон 13,6–15,0 ГГц (14,3 ГГц ± 5 %).
Расчёт CST Studio Suite 2024: ячейка бесконечной решётки (Флоке), 11.10.2026. Применение: {C['use']}.

1. СОСТАВ
Канал в металлической плите: волновод 10×5 ({fm(Lw - Lfl)} мм) → Е-рупор 5 → {fm(bap)} мм на длине {fm(Lfl)} мм; ёмкостная
диафрагма — 2 выступа {fm(hi)}×{fm(ti)} мм на широких стенках на {fm(zi)} мм от раскрыва. Стержень ⌀{fm(2 * rb)} (цилиндр {fm(Lc)} мм)
→ конус до ⌀{fm(2 * rt)} на длине {fm(Lr)} мм; высота над плитой {fm(H)} мм. Вставка и стержень — ε 2,55 (Rexolite 1422).

2. ХАРАКТЕРИСТИКИ (активный КСВН в бесконечной решётке)
По нормали: КСВН макс. в полосе {fm(v0[bd].max(), 2)}; минимумы в полосе {', '.join(fm(x, 2) for x, _ in pc.minima(f0, v0) if 13.6 <= x <= 15.0)} ГГц.
{chr(10).join(tab)}
Требование КСВН ≤ 1,25 выполняется по нормали и при малых углах; на краях сектора КСВН выше (см. таблицу) — это
активный КСВН бесконечной решётки, в конечной решётке и с вентилями на входах каналов он ниже (см. пакет решётки).

3. ДОПУЩЕНИЯ МОДЕЛИ
Бесконечная периодическая решётка; металл идеальный; ε 2,55, tgδ 5·10⁻⁴; порт — волна H10 в канале 10×5 ε 2,55.
ДН элемента в составе решётки — в пакете решётки (встроенные ДН всех элементов).

4. ФАЙЛЫ
01_STEP_STL — ячейка (металл, вставка, стержень; STEP/STL, мм); 02_CST — проект ячейки с результатами по углам и макрос CST 2024;
03_Чертежи — PDF (ячейка 4:1, вставка 5:1), PNG листов, DXF разреза 1:1; 04_Характеристики — активный КСВН, виды модели.
""")
print("\n".join(K.log))
print("готово:", K.root)
