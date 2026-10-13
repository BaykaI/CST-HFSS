# -*- coding: utf-8 -*-
"""24G_1x2Patch_EdgeFed_RT5880 — решётка 1×2 патчей 5,7 × 3,95 мм (шаг 9,2 мм по y), патчи развёрнуты врезками
навстречу, к нижнему подведена петля λ/2 (синфазность); тройник по оси, четвертьволновый трансформатор 0,58 мм × 2,3 мм
и линия 0,3 мм к боковому торцу x = +7,5 (порт). Rogers RT/duroid 5880 0,254 мм, медь 35 мкм; плата 15 × 24,2 мм."""
import importlib.util as _iu
import os as _os
_s = _iu.spec_from_file_location("_patch24_common", _os.path.join(_os.path.dirname(__file__), "_patch24_common.py"))
C = _iu.module_from_spec(_s); _s.loader.exec_module(C)

ZLINE = 81.6                    # волновое сопротивление линии у порта по CST (Port Information), Ом

ANT = dict(
    src="Patch Antenna/24G_1x2Patch_EdgeFed_RT5880.cst",
    latin="Patch1x2_24G_EdgeFed_RT5880",
    kind="pcb",
    name_ru="Решётка_патчей_1x2_торцевое_питание",
    material_ru="RT5880",
    pcb_material_ru="Rogers RT5880",
    f0=24.0,
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,          # патчи возбуждаются вдоль y -> E-плоскость yz (плоскость решётки)
    e_name="E-плоскость (yz, плоскость решётки)", h_name="H-плоскость (xz)",
    gerber_base="P1X2_RT5880",
    code="МГТУ.758751.018",
    title_ru="решётка 1×2 патчей 24 ГГц, RT5880",
    product_ru="Решётка 1×2 патчей 24 ГГц, RT5880",
    order_thickness_ru="0,254 мм (0,010\")",
    title_full_ru="Микрополосковая антенная решётка 1×2 (прямоугольные патчи с врезным питанием) 24 ГГц, питание "
                  "микрополоской с бокового торца платы, Rogers RT/duroid 5880 0,254 мм.",
    readme_ru="«24 GHz Edge-Fed 1x2 Patch Array on RT5880», материал 0.01 inch Rogers RT/duroid 5880.",
    z_ref=50.0,                  # HexTLM: нормировка решателя не работает -> S11, усиление, КПД к 50 Ом пересчитывает ghpkg
    cst_note_ru=("ВНИМАНИЕ: S11 в этом проекте нормирован к волновому сопротивлению линии порта (≈ %s Ом), как у автора: "
                 "фиксированная нормировка 50 Ом (Solver.AutoNormImpedance) в проекте с сеткой HexTLM решателем не "
                 "применяется (проверено). КСВН, реализованное усиление и полный КПД в ПАСПОРТ.txt и 04_Характеристики "
                 "пересчитаны к 50 Ом по Zref/Zлинии порта из результатов этого проекта." % str(ZLINE).replace(".", ",")),
    variants=[
        C.V0("εr 2,22 (верхний допуск RT5880)", materials={"Rogers RT5880 (lossy)": {"eps": 2.22}}),
        C.V0("медь 18 мкм (½ oz)", params={"MT": 0.018}),
    ],
)


def _geo(P):
    """Координаты модели CST (центр верхнего патча — 0; плата x ±x/2, y от −y/2−Sy до y/2)."""
    w, l, Sy, mw, d = P["w"], P["l"], P["Sy"], P["Mw81"], P["depth"]
    yl = -l / 2 - P["L1"]                                   # ось тройника / линии к порту
    return w, l, Sy, mw, d, yl


def dims_pcb(P, G):
    t = lambda x, y: C.T(G, x, y)
    w, l, Sy, mw, d, yl = _geo(P)
    x1, x2, yt = -w / 2, w / 2, l / 2
    ox, oy = G["origin"]
    ytop = oy + float(G["outline"][:, 1].max())
    Wb = float(G["outline"][:, 0].max())                     # правая кромка платы (Gerber)
    return [
        (t(x1, yt), t(x2, yt), 12, None, "h"),                                          # ширина патча
        (t(ox, yt), t(x1, yt), ("at", t(0, yt)[1], 12), None, "h"),                     # от левого края
        (t(x1, -yt), t(x1, yt), ("at", t(x1, 0)[0], -12), None, "v"),                   # длина патча
        (t(x2, yt), t(x2, ytop), ("at", Wb, 20), C.f(ytop - yt), "v"),                    # от верхнего края (цепочкой с шагом)
        (t(x2, yt), t(x2, yt - Sy), ("at", Wb, 20), None, "v"),                           # шаг решётки (справа от платы)
        (t(-ox, oy), t(-ox, yl), ("at", t(-ox, 0)[0], 10), C.f(yl - oy), "v"),          # ось линии к порту от низа
    ]


def detail_pcb(P, G):
    """А (20:1): тройник, трансформатор, петля и врезка нижнего патча."""
    t = lambda x, y: C.T(G, x, y)
    w, l, Sy, mw, d, yl = _geo(P)
    m57 = P["Mw57"]
    ytop2 = -Sy + l / 2                                     # верхняя кромка нижнего патча
    nh = (mw + 0.8) / 2                                     # полуширина выреза врезки
    yb_t, yb_b = -l / 2 - P["L1"] - 1.2 + mw / 2, None      # низ линии от верхнего патча (начало петли)
    ylo = yb_t - 1.3                                        # низ петли (внешняя кромка): 0,3 + Sl
    return dict(label="А", scale=(20, 1), win=(*t(-3.2, ytop2 - 1.2), *t(4.0, -l / 2 + 1.2)), dims=[
        (t(mw / 2, yl + m57 / 2), t(P["qw"], yl + m57 / 2), ("at", t(0, yl + 0.7)[1], 0), None, "h"),   # трансформатор
        dict(leader=t(1.2, yl - m57 / 2), dx=18, dy=-12, text="трансформатор %s" % C.f(m57)),
        dict(leader=t(mw / 2, ylo - 0.225), dx=30, dy=10, text="линии %s" % C.f(mw)),
        (t(-P["Sw"] - mw / 2, ylo + 0.3), t(-mw / 2, ylo - 0.075), ("at", t(0, ylo - 0.42)[1], 0), None, "h"),  # петля
        (t(-P["Sw"] + mw / 2, yb_t), t(-P["Sw"] + mw / 2, ylo), ("at", t(-P["Sw"] - mw / 2, 0)[0], -6), None, "v"),
        (t(mw / 2, ytop2), t(nh, ytop2), ("at", t(0, ytop2)[1], 5), None, "h"),                         # зазор врезки
        (t(nh, ytop2), t(nh, ytop2 - d), ("at", t(w / 2, 0)[0], 8), None, "v"),                          # глубина врезки
    ])


def notes_pcb(P, G):
    return ["Два патча %s × %s мм, шаг %s мм по y; врезки %s × %s мм навстречу друг другу." % (
                C.f(P["w"]), C.f(P["l"]), C.f(P["Sy"]), C.f(P["Mw81"] + 0.8), C.f(P["depth"])),
            "Линии %s мм; трансформатор %s × %s мм от оси; к нижнему патчу — петля (синфазность), фаски 0,3 × 45°." % (
                C.f(P["Mw81"]), C.f(P["Mw57"]), C.f(P["qw"])),
            "Нижний слой — сплошная медь (земля) во всю плату %s × %s мм." % (
                C.f(float(G["outline"][:, 0].max())), C.f(float(G["outline"][:, 1].max()))), C.NOTE_TOL]


def passport_extra(P, st):
    return C.passport(P, st, "RT5880", P["T"], P["MT"] * 1000, P["x"], P["y"] + P["Sy"], P["Mw81"], zline=ZLINE, native=False, aid="patch1x2_24_rt5880",
                      var_note=C.var_summary(st))


plot_vswr = C.plot_vswr      # свои графики: подпись полосы в легенде, усиление и КПД на разных панелях
plot_gain = C.plot_gain
plot_polar = C.plot_polar    # уровни колец ДН — в заголовке, не поверх кривых
order_note = C.order_note    # ЗАКАЗ_README: без маски, ENIG/иммерсионное серебро, травление ±0,02 мм
