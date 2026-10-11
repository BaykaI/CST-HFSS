# -*- coding: utf-8 -*-
"""1.575G_CircularlyPolarizedPatch_BackFed_Air — воздушный патч круговой поляризации: квадратная пластина 89,64 × 1 мм
(PEC) со срезанными углами (+x+y, −x−y; катет 12) над пластиной-землёй 150 × 150 × 1 (PEC), зазор 3,5 мм, 4 стойки ABS
(⌀7, штырь ⌀4 сквозь обе пластины, колпачок ⌀7 × 3 над патчем) в (±15; ±15). Питание снизу: штырь ⌀1,3 в (0; 22),
воздушный коаксиал 1,3/3 (50 Ом) длиной 9 мм, порт на его торце z = −10.
Металл/диэлектрик (kind=metal): STEP/STL тел; чертежи — свои (вид сверху, местные разрезы, развёртки пластин + DXF)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kdext  # noqa: E402

C = "component1:"
NAMES = {C + "solid2": "Пластина_земля_150x150x1", C + "patch": "Пластина_патч_89.64x1",
         C + "solid3": "Штырь_D1.3_питание", C + "solid4": "Воздух_окна_земли_(модель)",
         C + "solid5": "Коаксиал_центр_D1.3", C + "solid6": "Воздух_коаксиала_(модель)",
         C + "solid7": "Коаксиал_оплётка_D3-D4"}
DESC = {C + "solid2": "земля 150 × 150 × 1, z = −1…0; отверстия 4 × ⌀4 (стойки) и ⌀3 (коаксиал)",
        C + "patch": "патч 89,64 × 89,64 × 1, z = 3,5…4,5; срезы углов (+x+y, −x−y) катет 12; 4 отв. ⌀4",
        C + "solid3": "штырь питания ⌀1,3, z = −1…4,5, в точке (0; 22)",
        C + "solid4": "воздух в окне земли (кольцо ⌀1,3/⌀3) — не изготавливается",
        C + "solid5": "центральный проводник коаксиала ⌀1,3, z = −10…−1",
        C + "solid6": "воздушное заполнение коаксиала ⌀3 — не изготавливается",
        C + "solid7": "внешний проводник коаксиала ⌀3/⌀4, z = −10…−1"}
k = 0
for sx in ("", "_1", "_2", "_1_1"):
    k += 1
    NAMES[C + "solid8" + sx] = "Стойка_%d_колпачок_D7x3" % k
    NAMES[C + "solid9" + sx] = "Стойка_%d_втулка_D7xD4x3.5" % k
    NAMES[C + "solid10" + sx] = "Стойка_%d_штырь_D4" % k
    DESC[C + "solid8" + sx] = "стойка %d: колпачок ⌀7 × 3 над патчем (ABS), z = 4,5…7,5" % k
    DESC[C + "solid9" + sx] = "стойка %d: втулка ⌀7/⌀4 × 3,5 между пластинами (ABS), z = 0…3,5" % k
    DESC[C + "solid10" + sx] = "стойка %d: штырь ⌀4 сквозь пластины (ABS), z = −2…4,5" % k

ANT = dict(
    src="Patch Antenna/1.575G_CircularlyPolarizedPatch_BackFed_Air.cst",
    latin="Patch_CP_1p575G_BackFed_Air",
    kind="metal",
    name_ru="Патч_КП_срезанные_углы_питание_снизу",
    material_ru="воздух",
    f0=1.575,
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,
    e_name="Сечение yz (φ = 90°)", h_name="Сечение xz (φ = 0°)",
    cp=True, n_gain=11,
    code="GH-PATCHCPAIR",
    title_ru="воздушный патч КП 1,575 ГГц, питание снизу",
    product_ru="Патч КП 1,575 ГГц, воздух",
    title_full_ru=("Воздушная микрополосковая антенна круговой поляризации 1,575 ГГц (GPS L1): металлический квадратный "
                   "патч со срезанными углами на диэлектрических стойках над металлической землёй, питание снизу штырём."),
    readme_ru="«1.575 GHz Back-Fed Circularly-Polarized Patch Antenna on Air», материал PEC and air.",
    solid_names=NAMES, solid_desc=DESC,
    coord_ru=("начало — центр патча на верхней плоскости земли (z = 0); ось излучения +z; штырь питания в (0; 22); "
              "стойки в (±15; ±15); мм."),
    metal_material_ru="Al / латунь 1 мм, ABS",
    metal_fab_ru=("пластины — лист алюминия/латуни/меди 1 мм (лазер по DXF из 03_Чертежи); стойки — пластик (в модели ABS "
                  "εr 2,3): втулка ⌀7 × 3,5 + винт/штырь М4 + колпачок/гайка; питание — фланцевый SMA снизу."),
)
G_ = _kdext.install()
_f = _kdext.f_


# --------------------------------------------------------------------------------------------------------------------
def _loops(G, A, solid):
    L, _ = G["face_loops"](G["stl_of"](A, solid), "top")
    outer = [l for l, d in L if d % 2 == 0]
    holes = [l for l, d in L if d % 2 == 1]
    return max(outer, key=lambda l: abs(G["parea"](l))), holes


def _circ(G, l):
    c = l.mean(0)
    return (float(c[0]), float(c[1])), float(np.sqrt(abs(G["parea"](l)) / np.pi))


def _section(G, A, y, win):
    """Местный разрез плоскостью y: петли (x, z) тел, обрезанные окном win=(x1, z1, x2, z2); материал тела."""
    inf = G["info"](A)
    out = []
    for n, s in inf["solids"].items():
        if s["mat"] == "Vacuum":
            continue
        bb = s["bb"]
        if not (bb[2] < y < bb[3]):
            continue
        L, _ = G["slice_loops"](G["stl_of"](A, n), 1, y)
        for lp in L:
            c = G["clip_rect"](lp, *win)
            if len(c) >= 3 and abs(G["parea"](c)) > 1e-4:
                out.append((n, s["mat"], c))
    return out


def drawings_metal(G, A, P, d, logl, product):
    import drawlib as dl
    from matplotlib.backends.backend_pdf import PdfPages
    gnd, gh = _loops(G, A, C + "solid2")
    pat, ph = _loops(G, A, C + "patch")
    code = A["code"]
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    Lc = 2 * P["cut"]
    a = P["patch"] / 2
    fx = P["fixed"]
    yp = P["p"]

    # ---------------- лист 1: вид сверху 1:1 + местные разрезы 2:1
    S = dl.Sheet("A3", title="Общий вид, разрезы", code=code + "-00", material=A["metal_material_ru"], scale="1:1; 2:1",
                 sheet="1", sheets="2", product=product)
    V = G["View"](S, 1.0, 45 + 75, 112 + 75)            # центр модели -> (120; 187)
    V.poly(gnd)
    V.poly(pat)
    for sx in (-1, 1):
        for sy in (-1, 1):
            S.circle(V.P(sx * fx, sy * fx), 3.5)
            S.circle(V.P(sx * fx, sy * fx), 2.0, lw=dl.LW_THIN)
    S.circle(V.P(0, yp), 0.65)
    S.circle(V.P(0, yp), 1.5, lw=dl.LW_THIN, ls="--")
    S.center(V.P(-80, 0), V.P(80, 0))
    S.center(V.P(0, -80), V.P(0, 80))
    # линии разрезов
    for yy, lab in ((yp, "А"), (fx, "Б")):
        for xx, sg in ((-79, -1), (79, 1)):
            p1, p2 = V.P(xx, yy), V.P(xx + sg * 6, yy)
            S.line(p1, p2, 0.9, track=False)
        S.text(V.P(-82, yy)[0] - 2, V.P(-82, yy)[1] + 3.5, lab, size=1.2)
        S.text(V.P(82, yy)[0] + 2, V.P(82, yy)[1] + 3.5, lab, size=1.2)
    G["apply_dims"](V, [
        ((-75, -75), (75, -75), -12, None, "h"),
        ((-75, -75), (-75, 75), -14, None, "v"),
        ((-a, a), (a, a), ("at", 75, 10), None, "h"),
        ((a, -a), (a, a), ("at", 75, 10), None, "v"),
        ((-fx, -fx), (fx, -fx), ("at", -a, -8), None, "h"),
        ((-fx, -fx), (-fx, fx), ("at", -a, -8), None, "v"),
        ((0, 0), (0, yp), ("at", 0, 26), None, "v"),
        dict(leader=(-a + Lc / 2 - 0.5, -a + Lc / 2 + 0.5), dx=12, dy=-21, text="2 среза %s × 45°" % _f(Lc)),
        dict(leader=(fx + 2.5, -fx - 2.5), dx=14, dy=-12, text="4 стойки ⌀7"),
        dict(leader=(0.5, yp + 0.5), dx=12, dy=8, text="штырь ⌀%s" % _f(P["d"])),
    ])
    S.text(V.P(0, 0)[0], V.P(0, 75)[1] + 22, "Вид сверху (1:1)", size=1.1)
    # разрезы 2:1
    k2 = 2.0
    winA = (-15, -10.5, 15, 8.0)
    VA = G["View"](S, k2, 300 - 15 * k2, 222, winA[0], winA[1])
    for n, mat, lp in _section(G, A, yp, winA):
        VA.poly(lp, dl.LW_MAIN, hatch="////" if mat == "PEC" else "\\\\\\\\")
    G["apply_dims"](VA, [
        ((-15, 0), (-15, 3.5), -10, None, "v"),
        ((-15, -1), (-15, 0), ("at", -15, -22), None, "v"),
        ((-0.65, -10), (0.65, -10), -7, None, "h"),
        ((-1.5, -10), (1.5, -10), -15, None, "h"),
        ((-2, -10), (2, -10), -23, None, "h"),
        ((2, -10), (2, -1), 24, None, "v"),
        dict(leader=(9, 4.2), dx=20, dy=12, text="патч, лист 1"),
        dict(leader=(9, -0.5), dx=20, dy=-12, text="земля, лист 1"),
    ])
    S.text(VA.P(0, 8)[0], VA.P(0, 8)[1] + 9, "А–А (2:1, местный, через штырь)", size=1.0)
    winB = (5, -2.5, 25, 8.0)
    VB = G["View"](S, k2, 300 - 10 * k2, 112, winB[0], winB[1])
    for n, mat, lp in _section(G, A, fx, winB):
        VB.poly(lp, dl.LW_MAIN, hatch="////" if mat == "PEC" else "\\\\\\\\")
    G["apply_dims"](VB, [
        ((fx - 3.5, 7.5), (fx + 3.5, 7.5), 8, None, "h"),
        ((fx - 3.5, 4.5), (fx - 3.5, 7.5), -10, None, "v"),
        ((fx + 3.5, 0), (fx + 3.5, 3.5), 16, None, "v"),
        ((fx - 2, -2), (fx + 2, -2), -8, None, "h"),
        ((fx - 3.5, -2), (fx - 3.5, -1), ("at", 5, -10), None, "v"),
    ])
    S.text(VB.P(15, 8)[0], VB.P(15, 8)[1] + 17, "Б–Б (2:1, местный, через стойку)", size=1.0)
    S.notes(["Металл — пластины 1 мм (в модели PEC), стойки — пластик (в модели ABS εr 2,3); штриховка ////— металл, "
             "\\\\\\\\ — пластик.",
             "Коаксиал в модели воздушный 1,3/3 (50 Ом); реально — фланцевый SMA снизу (см. ПАСПОРТ).",
             "Начало координат — центр патча на верхней плоскости земли; STEP/STL — 01_STEP_STL."], x=25, y=28)
    G["draw_check"](S, pdf, d / "Лист1_Общий_вид.png", logl)

    # ---------------- лист 2: развёртки пластин 1:1
    S = dl.Sheet("A3", title="Пластины: земля, патч", code=code + "-01", material="Лист Al/латунь 1 мм", scale="1:1",
                 sheet="2", sheets="2", product=product)
    V = G["View"](S, 1.0, 45 + 75, 100 + 75)
    V.poly(gnd)
    for l in gh:
        c, r = _circ(G, l)
        S.circle(V.P(*c), r)
    S.center(V.P(-80, 0), V.P(80, 0))
    S.center(V.P(0, -80), V.P(0, 80))
    G["apply_dims"](V, [
        ((-75, -75), (75, -75), -12, None, "h"),
        ((-75, -75), (-75, 75), -14, None, "v"),
        ((-fx, fx), (fx, fx), ("at", 75, 10), None, "h"),
        ((fx, -fx), (fx, fx), ("at", 75, 10), None, "v"),
        ((0, 0), (0, yp), ("at", 0, -40), None, "v"),
        dict(leader=(fx + 1.4, fx + 1.4), dx=26, dy=18, text="4 отв. ⌀4"),
        dict(leader=(1.0, yp + 1.1), dx=-30, dy=22, text="⌀%s (коаксиал)" % _f(P["dg"])),
    ])
    S.text(V.P(0, 0)[0], V.P(0, 75)[1] + 22, "Земля 150 × 150, лист 1 мм, 1 шт.", size=1.1)
    V2 = G["View"](S, 1.0, 245 + a, 120 + a)
    V2.poly(pat)
    for l in ph:
        c, r = _circ(G, l)
        S.circle(V2.P(*c), r)
    S.circle(V2.P(0, yp), P["d"] / 2)
    S.center(V2.P(-a - 5, 0), V2.P(a + 5, 0))
    S.center(V2.P(0, -a - 5), V2.P(0, a + 5))
    G["apply_dims"](V2, [
        ((-a, -a), (a, -a), -12, None, "h"),
        ((a, -a), (a, a - Lc), 12, None, "v"),
        ((-a, -a + Lc), (-a, a), -12, None, "v"),
        ((a - Lc, a), (a, a), 10, None, "h"),
        ((-a, -a), (-a + Lc, -a), ("at", -a, -22), None, "h"),
        ((-fx, -fx), (fx, -fx), ("at", -a, -22), None, "h"),
        ((0, 0), (0, yp), ("at", 0, 30), None, "v"),
        dict(leader=(fx + 1.4, -fx - 1.4), dx=6, dy=-14, text="4 отв. ⌀4"),
        dict(leader=(-0.5, yp + 0.5), dx=-12, dy=14, text="⌀%s под штырь" % _f(P["d"])),
    ])
    S.text(V2.P(0, 0)[0], V2.P(0, a)[1] + 40, "Патч %s × %s, лист 1 мм, 1 шт." % (_f(P["patch"]), _f(P["patch"])), size=1.1)
    S.notes(["Размеры в мм по параметрам проекта CST; контуры — DXF 1:1 (лазерная резка), допуск контура ±0,1.",
             "Срезы углов патча — у углов (+x +y) и (−x −y) при штыре на +y (задают направление вращения).",
             "Отверстие ⌀1,3 в патче — под штырь SMA (в модели штырь припаян встык, отверстия нет)."], x=25, y=28)
    G["draw_check"](S, pdf, d / "Лист2_Пластины.png", logl)
    pdf.close()
    # DXF 1:1
    import ezdxf
    for nm, outer, holes, extra in (("Пластина_земля_1-1.dxf", gnd, gh, []),
                                    ("Пластина_патч_1-1.dxf", pat, ph, [((0.0, yp), P["d"] / 2)])):
        doc = ezdxf.new("R2010")
        doc.layers.add("CUT", color=7)
        msp = doc.modelspace()
        msp.add_lwpolyline([tuple(p) for p in outer], close=True, dxfattribs={"layer": "CUT"})
        for l in holes:
            c, r = _circ(G, l)
            msp.add_circle(c, r, dxfattribs={"layer": "CUT"})
        for c, r in extra:
            msp.add_circle(c, r, dxfattribs={"layer": "CUT"})
        doc.saveas(str(d / nm))


def passport_extra(P, st):
    G = _kdext._G
    txt, S = _kdext.cp_text(G, _kdext.cur_A(), st)
    return dict(
        char=txt,
        assume=("Все металлические тела — идеальный проводник (PEC): потерь в металле нет, КПД ≈ 100 % (реально — "
                "0,98–0,99 для Al/латуни). Стойки — ABS εr 2,3 без потерь. Питание — волноводный (коаксиальный) порт "
                "на торце воздушного коаксиала 1,3/3 мм (≈ 50 Ом) длиной 9 мм под землёй; штырь ⌀1,3 от земли до патча "
                "(сквозь патч не выходит). Разъём, крепёж, кабель не моделировались. Земля 150 × 150 мм."),
        fab=("Пластины — лист 1 мм: земля 150 × 150 и патч %s × %s со срезами углов (катет %s) — лазерная резка по DXF "
             "(03_Чертежи), материал — алюминий АМг/Д16, латунь или медь; плоскостность важна: зазор %s мм задаёт "
             "частоту (±0,2 мм зазора сдвигают резонанс на единицы МГц и разнос мод КП).\n"
             "Стойки — 4 шт. пластик (капролон/нейлон/ABS) ⌀7 × %s мм + винт М4 (нейлон) с гайкой/колпачком; металлический "
             "крепёж в зоне патча не применять.\n"
             "Питание — фланцевый SMA снизу земли, центральный штырь удлинить до патча (⌀1,27–1,3, длина над землёй "
             "%s мм) и пропаять в отверстие ⌀1,3 патча. В модели коаксиал воздушный 1,3/3; у SMA с PTFE диаметр "
             "изолятора 4,1 — окно в земле расширить под изолятор разъёма; влияние — малое (сдвиг согласования).\n"
             "Подстройка: частота — размер патча (−1 %% размера → +1 %% частоты); баланс мод КП — катет срезов." % (
                 _f(P["patch"]), _f(P["patch"]), _f(2 * P["cut"]), _f(P["thick"]), _f(P["thick"]),
                 _f(P["thick"] + P["T"]))),
    )


def post_package(G, A, st, PK):
    """Материал Vacuum (воздух в коаксиале и окне земли) генератор пишет как «εr ?» — заменить на понятное."""
    for p in (PK / "ПАСПОРТ.txt", PK / "01_STEP_STL" / "README.txt"):
        t = p.read_text(encoding="utf-8")
        p.write_text(t.replace("Vacuum — εr ?, tgδ 0", "воздух/вакуум — εr 1"), encoding="utf-8")
