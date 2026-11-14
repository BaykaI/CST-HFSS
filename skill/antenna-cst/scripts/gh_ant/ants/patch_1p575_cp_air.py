# -*- coding: utf-8 -*-
"""1.575G_CircularlyPolarizedPatch_BackFed_Air — воздушный патч круговой поляризации: квадратная пластина 89,64 × 1 мм
(PEC) со срезанными углами (+x+y, −x−y; катет 12) над пластиной-землёй 150 × 150 × 1 (PEC), зазор 3,5 мм, 4 стойки ABS
(⌀7, штырь ⌀4 сквозь обе пластины, колпачок ⌀7 × 3 над патчем) в (±15; ±15). Питание снизу: штырь ⌀1,3 в (0; 22),
воздушный коаксиал 1,3/3 (50 Ом) длиной 9 мм, порт на его торце z = −10.
Металл/диэлектрик (kind=metal): STEP/STL тел; чертежи — свои, по ЕСКД (общий вид с местными разрезами, чертежи
пластин земли и патча + DXF 1:1)."""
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
    code="МГТУ.464656.023",
    code_gnd="МГТУ.741124.024", code_pat="МГТУ.741124.025",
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


def _corner(S, V, a, Lc, sides, lw=0.25):
    """Срезанные углы патча (s·a, s·a): тонкие (lw, мм) продолжения контурных линий до точки их пересечения — от неё
    проводятся выносные линии габаритных размеров (ГОСТ 2.307)."""
    for s in sides:
        S.line(V.P(s * (a - Lc), s * a), V.P(s * a, s * a), lw)
        S.line(V.P(s * a, s * (a - Lc)), V.P(s * a, s * a), lw)


def drawings_metal(G, A, P, d, logl, product):
    """Чертежи по ЕСКД (функции ghpkg: eskd-лист, раскладка, проверка наездов):
    <code>ВО «Чертёж общего вида» — вид сверху 1:1, местные разрезы А–А (через штырь) и Б–Б (через стойку) 2:1,
    позиции и таблица составных частей (ГОСТ 2.109); <code_gnd> «Пластина земли», <code_pat> «Пластина патча» — 1:1, ТТ.
    DXF 1:1 пластин для лазерной резки (при перерисовке, A['_redraw'], не трогаются)."""
    from matplotlib.backends.backend_pdf import PdfPages
    E, View, apply_dims, fm_ = G["E"], G["View"], G["apply_dims"], G["fm"]
    gnd, gh = _loops(G, A, C + "solid2")
    pat, ph = _loops(G, A, C + "patch")
    inf = G["info"](A)
    code = A["code"] + "ВО"             # чертёж общего вида антенны
    cg, cpt = A["code_gnd"], A["code_pat"]   # пластины земли и патча (детали)
    pdf = PdfPages(d / ("Чертежи_%s.pdf" % A["latin"]))
    Lc = 2 * P["cut"]
    a = P["patch"] / 2
    fx = P["fixed"]
    yp = P["p"]
    mat_pl = "%s, лист 1 мм" % G["MAT_METAL"]
    vol = lambda names: sum(inf["solids"][n]["vol"] for n in names)
    m_gnd, m_pat = vol([C + "solid2"]) * G["RHO_METAL"], vol([C + "patch"]) * G["RHO_METAL"]
    abs_ = [n for n, s in inf["solids"].items() if s["mat"] == "ABS"]
    m_tot = m_gnd + m_pat + vol(abs_) * 1.05e-3 + vol([C + "solid3"]) * 8.5e-3
    sheets = []
    hatch = lambda mat: "////" if mat == "PEC" else "xx"          # металл — 45°, пластик — сетка (ГОСТ 2.306)

    def section(S, V, y, win, k):
        for n, mat, lp in _section(G, A, y, win):
            if G["_thin"](lp, k):
                V.poly(lp, E.LW_MAIN, fill="k")
            else:
                V.poly(lp, E.LW_MAIN, hatch=hatch(mat))

    def sect_item(y, win, lab, dims, pos):
        """Местный разрез плоскостью y в окне win = (x1, z1, x2, z2), 2:1: волнистая граница, размеры, позиции."""
        def fn(S, k, X0, Y0):
            k2 = 2.0
            V = View(S, k2, X0, Y0, win[0], win[1])
            n0 = G["_mark"](S)
            section(S, V, y, win, k2)
            full = [lp for _, _, lp in _section(G, A, y, (-1e3, -1e3, 1e3, 1e3))]
            G["_wavy_frame"](S, n0, X0, Y0, (win[2] - win[0]) * k2, (win[3] - win[1]) * k2,
                             lambda pt: any(G["inside"](((pt[0] - X0) / k2 + win[0], (pt[1] - Y0) / k2 + win[1]), L)
                                            for L in full))
            apply_dims(V, dims)
            for i, uv, dxy in pos:
                t = V.P(*uv)
                S.leader(t, (t[0] + dxy[0], t[1] + dxy[1]), str(i), ha="left" if dxy[0] >= 0 else "right",
                         size=E.S50, arrow=False, dot=True)
            bb = G["_bbox_since"](S, n0)
            E.view_label(S, X0 + (win[2] - win[0]) * k2 / 2, bb[3] + 6, lab, E.scale_str(k2))
        return fn

    # ---------------- -00: общий вид
    def top(S, k, X0, Y0):
        V = View(S, 1.0, X0 + 75, Y0 + 75)
        V.poly(gnd)
        V.poly(pat)
        _corner(S, V, a, Lc, (1,), E.LW_THIN)     # размеры 89,64 — от точки пересечения продолжений контура
        for sx in (-1, 1):
            for sy in (-1, 1):
                S.circle(V.P(sx * fx, sy * fx), 3.5)
                S.circle(V.P(sx * fx, sy * fx), 2.0, lw=E.LW_THIN)
        S.circle(V.P(0, yp), 0.65)
        S.circle(V.P(0, yp), 1.5, lw=E.LW_THIN, ls=E.LS_HIDDEN, track=False)
        S.center(V.P(-80, 0), V.P(80, 0))
        S.center(V.P(0, -80), V.P(0, 80))
        for yy, lab in ((yp, "А"), (-fx, "Б")):          # секущие плоскости местных разрезов (ГОСТ 2.305)
            G["kd_cutmark"](S, V.P(-85, yy), (1, 0), lab, (0, 1))
            G["kd_cutmark"](S, V.P(85, yy), (-1, 0), lab, (0, 1))
        apply_dims(V, [
            # габариты на общем виде — справочные (ГОСТ 2.109); с допусками — на чертеже пластины МГТУ.741124.024
            ((-75, -75), (75, -75), -12, "%s*", "h"),
            ((-75, -75), (-75, 75), -16, "%s*", "v"),
            ((-a, a), (a, a), ("at", 75, 10), None, "h"),
            ((a, -a), (a, a), ("at", 75, 18), None, "v"),
            ((-fx, -fx), (fx, -fx), ("at", -a, -8), None, "h"),
            ((-fx, -fx), (-fx, fx), ("at", -a, -8), None, "v"),
            ((0, 0), (0, yp), ("at", 0, 26), None, "v"),
            # срезы углов — размером фаски (замечание рецензента 13.11.2026: не выноской от кромки)
            dict(chamfer=(-a, -a), e=(1, 0), f=(0, 1), c=Lc, drop=8, pos=(-6, -13),
                 text="%s×45°" % fm_(Lc), count="2 фаски"),
            dict(leader=(fx + 2.5, -fx - 2.5), dx=4, dy=-46, text="4 стойки ⌀7"),
            dict(leader=(0.5, yp + 0.5), dx=12, dy=8, text="штырь ⌀%s" % fm_(P["d"])),
        ])
        for i, uv, dxy in ((1, (62, 62), (18, 22)), (2, (-25, 10), (-33, 50))):
            t = V.P(*uv)
            S.leader(t, (t[0] + dxy[0], t[1] + dxy[1]), str(i), ha="left" if dxy[0] >= 0 else "right",
                     size=E.S50, arrow=False, dot=True)

    secA = sect_item(yp, (-15, -10.5, 15, 8.0), "А–А", [
        ((-15, 0), (-15, 3.5), -10, None, "v"),
        ((-15, -1), (-15, 0), ("at", -15, -22), None, "v"),
        ((-0.65, -10), (0.65, -10), -7, "⌀%s", "h"),
        ((-1.5, -10), (1.5, -10), -15, "⌀%s", "h"),
        ((-2, -10), (2, -10), -23, "⌀%s", "h"),
        ((2, -10), (2, -1), 24, None, "v"),
        # видимые рёбра за секущей плоскостью (замечание рецензента 13.11.2026): кромки отверстия ⌀3 в земле
        # (z = 0, −1) и торец трубки соединителя (z = −10) в зазоре между штырём и стенкой
        *[dict(edge=((s * 0.65, z), (s * 1.5, z))) for s in (-1, 1) for z in (0.0, -1.0, -10.0)],
    ], [(6, (0.0, 2.0), (16, 22)), (7, (-1.75, -6.0), (-22, -8))])
    secB = sect_item(-fx, (-25, -2.5, -5, 8.0), "Б–Б", [
        ((-fx - 3.5, 7.5), (-fx + 3.5, 7.5), 8, "⌀%s", "h"),
        ((-fx - 3.5, 4.5), (-fx - 3.5, 7.5), -10, None, "v"),
        ((-fx + 3.5, 0), (-fx + 3.5, 3.5), 16, None, "v"),
        ((-fx - 2, -2), (-fx + 2, -2), -12, "⌀%s", "h"),     # ниже выноски поз. 4 (подложка числа её не прерывает)
        ((-fx - 3.5, -2), (-fx - 3.5, -1), ("at", -25, -10), None, "v"),
    ], [(3, (-fx - 2.75, 1.75), (-14, -16)), (4, (-fx + 0.5, -1.5), (25, -6)), (5, (-fx + 2.0, 6.0), (18, 12))])
    rows = [["1", cg, "Пластина земли", "1", "%s; %s кг" % (mat_pl, G["mass_str"](m_gnd))],
            ["2", cpt, "Пластина патча", "1", "%s; %s кг" % (mat_pl, G["mass_str"](m_pat))],
            ["3", "", "Втулка ⌀7/⌀4 × 3,5", "4", "АБС-пластик или капролон"],
            ["4", "", "Винт М4 × 6,5", "4", "пластик (полиамид)"],
            ["5", "", "Гайка-колпачок М4", "4", "пластик (полиамид)"],
            ["6", "", "Штырь питания ⌀1,3", "1", "центральный контакт поз. 7"],
            ["7", "", "Соединитель коаксиальный", "1", "типа SMA (розетка), фланцевый"]]
    table = dict(cols=["Поз.", "Обозначение", "Наименование", "Кол.", "Примечание"], rows=rows,
                 widths=[11, 40, 56, 11, 67], title="Составные части")
    tt0 = ["* Размеры для справок.",
           "Зазор 3,5 мм между пластинами поз. 1 и 2 обеспечить втулками поз. 3.",
           "Металлический крепёж в зоне патча не применять.",
           "Соединитель поз. 7 установить снизу пластины поз. 1; штырь поз. 6 пропаять в отверстие пластины поз. 2.",
           "Модель (формат STEP) — папка 01_STEP_STL."]
    title0 = "%s\nЧертёж общего вида" % product

    def build0(v):
        return G["_sheet_auto"](title0, code, "", G["mass_str"](m_tot), [top, secA, secB], tt0, [1.0],
                                table=table, ds=v["ds"], sheet="", sheets="1")
    S, k, _ = G["_best_sheet"](build0, [dict(ds=E.S35), dict(ds=E.S25)])
    G["draw_check"](S, pdf, d / "Лист1_Общий_вид.png", logl)
    sheets.append(("Лист1_Общий_вид", code, title0, "A3", "1:1; А–А, Б–Б 2:1", S.dsize))

    # ---------------- -01, -02: пластины
    tt_pl = lambda dxf, extra: [
        "Допускается замена материала на латунь Л63 или медь М1 толщиной 1 мм.",
        "Контур и отверстия — лазерная или гидроабразивная резка по файлу %s (формат DXF, 1:1)." % dxf,
        "Неуказанные предельные отклонения размеров ±0,1 мм.",
        "Допуск плоскостности 0,2 мм.",
        "Кромки после резки зачистить от грата."] + extra

    def plate_gnd(S, k, X0, Y0):
        V = View(S, 1.0, X0 + 75, Y0 + 75)
        V.poly(gnd)
        for l in gh:
            c, r = _circ(G, l)
            S.circle(V.P(*c), r)
            S.cross(V.P(*c), r, 2.0)
        S.center(V.P(-80, 0), V.P(80, 0))
        S.center(V.P(0, -80), V.P(0, 80))
        apply_dims(V, [
            # габариты — с предельными отклонениями (ТТ: неуказанные ±0,1; замечание рецензента 13.11.2026)
            ((-75, -75), (75, -75), -12, "%s±0,1", "h"),
            ((-75, -75), (-75, 75), -14, "%s±0,1", "v"),
            ((-fx, fx), (fx, fx), ("at", 75, 10), None, "h"),
            ((fx, -fx), (fx, fx), ("at", 75, 10), None, "v"),
            ((0, 0), (0, yp), ("at", 0, -40), None, "v"),
            dict(leader=(fx + 1.4, fx + 1.4), dx=26, dy=18, text="4 отв. ⌀4"),
            dict(leader=(1.0, yp + 1.1), dx=-30, dy=22, text="⌀%s (коаксиал)" % fm_(P["dg"])),
        ])

    def plate_pat(S, k, X0, Y0):
        V = View(S, 1.0, X0 + a, Y0 + a)
        V.poly(pat)
        _corner(S, V, a, Lc, (1, -1), E.LW_THIN)       # продолжения кромок до вершин срезанных углов
        for l in ph:
            c, r = _circ(G, l)
            S.circle(V.P(*c), r)
            S.cross(V.P(*c), r, 2.0)
        S.circle(V.P(0, yp), P["d"] / 2)
        S.center(V.P(-a - 5, 0), V.P(a + 5, 0))
        S.center(V.P(0, -a - 5), V.P(0, a + 5))
        apply_dims(V, [
            # габариты — от вершин срезанных углов, с предельными отклонениями (ТТ: ±0,1); срезы — размером фаски
            # «12×45°, 2 фаски» (замечания рецензента 13.11.2026: габарит с допуском, фаска размером, не выноской)
            ((-a, -a), (a, -a), -12, "%s±0,1", "h"),
            ((a, -a), (a, a), 24, "%s±0,1", "v"),
            dict(chamfer=(-a, -a), e=(0, 1), f=(1, 0), c=Lc, drop=10, pos=(-8, -26),
                 text="%s×45°" % fm_(Lc), count="2 фаски"),
            ((-fx, -fx), (fx, -fx), ("at", -a, -22), None, "h"),
            ((fx, -fx), (fx, fx), ("at", a, 12), None, "v"),
            ((0, 0), (0, yp), ("at", 0, 30), None, "v"),
            dict(leader=(fx + 1.4, -fx - 1.4), dx=2.2, dy=-13.6, text="4 отв. ⌀4"),
            dict(leader=(-0.5, yp + 0.5), dx=-12, dy=30, text="⌀%s под штырь" % fm_(P["d"])),
        ])

    for nm, fn, cd, ttl, mass, tt in (
            ("Лист2_Пластина_земли", plate_gnd, cg, "Пластина земли", m_gnd,
             tt_pl("Пластина_земля_1-1.dxf", ["Отверстие ⌀%s — под изолятор соединителя поз. 7 по %s; при большем "
                                              "диаметре изолятора — увеличить по изолятору." % (
                                                  fm_(P["dg"]), code)])),
            ("Лист3_Пластина_патча", plate_pat, cpt, "Пластина патча", m_pat,
             tt_pl("Пластина_патч_1-1.dxf", [
                 "Отверстие ⌀%s — под штырь питания (поз. 6 по %s)." % (fm_(P["d"]), code)]))):
        title = "%s\n%s" % (ttl, product)

        def build(v, fn=fn, cd=cd, title=title, mass=mass, tt=tt):
            S, k = G["_sheet_auto"](title, cd, mat_pl, G["mass_str"](mass), [fn], tt, [1.0], ds=v["ds"])
            if S is not None:
                G["gen_rough_none"](S)
            return S, k
        S, k, _ = G["_best_sheet"](build, [dict(ds=E.S35), dict(ds=E.S25)])
        G["draw_check"](S, pdf, d / (nm + ".png"), logl)
        sheets.append((nm, cd, title, "A3", "1:1", S.dsize))
    pdf.close()
    if not A.get("_redraw"):             # DXF 1:1 пластин для лазерной резки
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
    G["readme_drawings"](d, product, sheets, ", общий вид — ГОСТ 2.109/2.119, шероховатость пластин (знак без "
                                             "удаления материала) — ГОСТ 2.309", [
        "Пластина_земля_1-1.dxf, Пластина_патч_1-1.dxf — контуры пластин 1:1 (мм модели, слой CUT) для лазерной резки "
        "— не чертежи."])
    return sheets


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
        p.write_text(t.replace("Vacuum — εr ?, tgδ 0", "воздух/вакуум — εr 1")
                      .replace("чертёж ЕСКД (PDF, 2 листа; PNG и DXF каждого листа; обозначение — в README папки) + DXF 1:1;", "чертёж общего вида и чертежи пластин земли и патча (PDF, 3 листа; PNG и DXF каждого листа; обозначения — в README папки) + DXF 1:1 пластин;"), encoding="utf-8")
