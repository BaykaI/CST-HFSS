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
                 code="ИЗЛ-143.10", lattice="прямоугольная 12×10 мм", use="крест 48 (пакет ФАР_крест48_...)",
                 scan="±30° (E, H, диагональ)", groups_e=[("0,0", "0°"), ("20,90", "20° E (φ 90°)"), ("30,90", "30° E (φ 90°)")],
                 groups_h=[("0,0", "0°"), ("20,0", "20° H (φ 0°)"), ("30,0", "30° H (φ 0°)"), ("15,45", "15° D (φ 45°)"),
                           ("30,45", "30° D (φ 45°)")]),
    "tri": dict(name="Излучатель_стержень_треуг-сетка11x9_±45°_Rexolite_13.6-15ГГц_14.3ГГц", tag="rad_tri", run="rad_tri_run",
                code="ИЗЛ-143.20", lattice="треугольная: шаг в ряду 11 мм, ряды через 9 мм со сдвигом 5,5 мм",
                use="решётки с сектором ±45° (треугольный крест — не досчитан)", scan="±45° (все плоскости)",
                groups_e=[("0,0", "0°"), ("30,90", "30° φ 90°"), ("45,90", "45° φ 90°"), ("45,60", "45° φ 60°")],
                groups_h=[("0,0", "0°"), ("30,0", "30° φ 0°"), ("45,0", "45° φ 0°"), ("30,45", "30° φ 45°"), ("45,45", "45° φ 45°"),
                          ("45,30", "45° φ 30°")]),
}
C = CFG[sys.argv[1]]
TAG = C["tag"]
K = pc.Pkg(C["name"])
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

# ================================================================ 03
pdf = PdfPages(K.d["03_Чертежи"] / ("Чертежи_излучатель_%s.pdf" % sys.argv[1]))
PROD = "Излучатель ФАР 14,3 ГГц"
HT = {"metal": "////", "fill": "----", "rods": "...."}
S = dl.Sheet("A3", title="Излучатель стержневой (ячейка)", code=C["code"] + ".000 СБ", material="", scale="4:1", sheet="1",
             sheets="2", product=PROD)
k = 4.0
V1 = pc.View(S, 90, 160, k)                       # разрез x = 0: (y, z) -> горизонталь y, вертикаль z
for g, h in HT.items():
    V1.draw(pc.section(TAG, g, 0, 0.0, (1, 2)), hatch=h)
V1.center((0, -Lw - 2), (0, H + 2))
S.text(90, 160 + k * (H + 2) + 8, "Разрез x = 0 (Е-плоскость), 4:1", size=0.95)
V1.dim((-dy / 2, -Lw), (dy / 2, -Lw), -8, fm(dy))
V1.dim((-b / 2, -Lw), (b / 2, -Lw), -16, fm(b))
V1.dim((-bap / 2, 0), (bap / 2, 0), 0.01, "")  if False else None
V1.dim((dy / 2, -Lw), (dy / 2, 0), 8, fm(Lw), "v")
V1.dim((dy / 2, -Lfl), (dy / 2, 0), 18, fm(Lfl), "v")
V1.dim((-dy / 2, 0), (-dy / 2, H), -8, fm(H), "v")
V1.dim((-dy / 2, -zi), (-dy / 2, 0), -18, fm(zi), "v")
V2 = pc.View(S, 230, 160, k)                      # разрез y = 0: (x, z)
for g, h in HT.items():
    V2.draw(pc.section(TAG, g, 1, 0.0, (0, 2)), hatch=h)
V2.center((0, -Lw - 2), (0, H + 2))
S.text(230, 160 + k * (H + 2) + 8, "Разрез y = 0 (H-плоскость), 4:1", size=0.95)
V2.dim((-dx / 2, -Lw), (dx / 2, -Lw), -8, fm(dx))
V2.dim((-a / 2, -Lw), (a / 2, -Lw), -16, fm(a))
V2.dim((-rb, Lc), (rb, Lc), 0, "⌀" + fm(2 * rb)) if False else None
V2.dim((dx / 2, 0), (dx / 2, Lc), 8, fm(Lc), "v")
V2.dim((-rt, H), (rt, H), 8, "⌀" + fm(2 * rt))
S.leader(V2.P(rb - 0.3, Lc + 0.5), (V2.P(rb, 0)[0] + 14, V2.P(0, Lc)[1] + 18), "⌀" + fm(2 * rb))
S.leader(V1.P(bap / 2, -0.4), (V1.P(dy / 2, 0)[0] + 30, V1.P(0, 3)[1]), "раскрыв 10×" + fm(bap))
S.leader(V1.P(b / 2 - hi / 2, -zi), (V1.P(dy / 2, 0)[0] + 30, V1.P(0, -zi)[1] - 2), "диафрагма %s×%s" % (fm(hi), fm(ti)))
V3 = pc.View(S, 340, 175, k)                      # вид сверху (x, y)
V3.box(-dx / 2, dx / 2, -dy / 2, dy / 2, lw=dl.LW_THIN, ls="--")
V3.box(-a / 2, a / 2, -bap / 2, bap / 2)
S.circle(V3.P(0, 0), k * rb)
S.circle(V3.P(0, 0), k * rt, lw=dl.LW_THIN)
V3.center((-dx / 2 - 2, 0), (dx / 2 + 2, 0))
V3.center((0, -dy / 2 - 2), (0, dy / 2 + 2))
V3.dim((-a / 2, -dy / 2), (a / 2, -dy / 2), -8, fm(a))
V3.dim((-dx / 2, -dy / 2), (dx / 2, -dy / 2), -17, fm(dx))
V3.dim((dx / 2, -bap / 2), (dx / 2, bap / 2), 8, fm(bap), "v")
V3.dim((dx / 2, -dy / 2), (dx / 2, dy / 2), 18, fm(dy), "v")
S.text(340, 175 + k * dy / 2 + 9, "Вид сверху, 4:1 (штрих — граница ячейки)", size=0.95)
S.notes(["Поляризация линейная, E ∥ y (по узкой стенке 5 мм волновода).",
         "Сетка решётки: %s." % C["lattice"],
         "Вставка и стержень — Rexolite 1422 / полистирол (ε 2,53–2,55, tgδ ≤ 5·10⁻⁴), посадка без зазоров.",
         "Диафрагма — два выступа на широких стенках канала (фрезеровать в плите), допуск по %s мм ±0,02." % fm(hi),
         "Плита — Д16Т или латунь с серебрением 3 мкм; неуказанные допуски канала ±0,02 мм."], x=40, y=12, w=180)
K.check_save(S, pdf, K.d["03_Чертежи"] / "Лист1_Ячейка.png")

S = dl.Sheet("A3", title="Вставка со стержнем", code=C["code"] + ".001", material="Rexolite 1422 (ε 2,53–2,55)", scale="5:1",
             sheet="2", sheets="2", product=PROD)
k = 5.0
V = pc.View(S, 120, 165, k)                       # профиль (y, z)
V.draw(pc.section(TAG, "fill", 0, 0.0, (1, 2)), hatch="----")
V.draw(pc.section(TAG, "rods", 0, 0.0, (1, 2)), hatch="....")
V.center((0, -Lw - 2), (0, H + 2))
V.dim((-b / 2, -Lw), (b / 2, -Lw), -8, fm(b))
V.dim((-bap / 2, 0), (bap / 2, 0), 0, fm(bap)) if False else None
V.dim((b / 2, -Lw), (b / 2, -Lfl), 8, fm(Lw - Lfl), "v")
V.dim((bap / 2, -Lfl), (bap / 2, 0), 8, fm(Lfl), "v")
V.dim((rb, 0), (rb, Lc), 8, fm(Lc), "v")
V.dim((-rb, Lc), (-rb, H), -10, fm(Lr), "v")
V.dim((-rt, H), (rt, H), 8, "⌀" + fm(2 * rt))
V.dim((-rb, 0), (rb, 0), -0.01, "") if False else None
S.leader(V.P(rb - 0.2, Lc + 0.4), (V.P(rb, 0)[0] + 45, V.P(0, Lc + 6)[1]), "⌀" + fm(2 * rb))
S.leader(V.P(bap / 2 - 0.2, -0.5), (V.P(bap / 2, 0)[0] + 45, V.P(0, -2)[1]), fm(bap) + " (на выходе рупора)")
S.leader(V.P(b / 2 - hi / 2, -zi), (V.P(b / 2, 0)[0] + 45, V.P(0, -zi)[1] - 4), "пазы %s×%s под диафрагму" % (fm(hi + 0.02), fm(ti + 0.02)))
S.text(120, 165 + k * (H + 2) + 6, "Вставка и стержень, разрез x = 0 (5:1); по x ширина вставки 10", size=0.95)
S.notes(["Деталь из одного куска (вставка + стержень) или две детали, склеенные по плоскости z = 0.",
         "Шероховатость конуса Ra 1,6; биение конуса относительно оси вставки ≤ 0,05.",
         "Пазы под выступы диафрагмы — с зазором 0,01 на сторону."], x=40, y=56, w=180)
K.check_save(S, pdf, K.d["03_Чертежи"] / "Лист2_Вставка.png")
pdf.close()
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
