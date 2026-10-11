# -*- coding: utf-8 -*-
"""24G_1x5Series_EdgeFed_RT5880 — линейка из 5 патчей с последовательным питанием (series-fed) вдоль y; патчи
питаются по кромке (без врезок) линиями 0,3 мм длиной 4 мм. Вход: 50 Ом 0,7 мм от торца y = −6, трансформатор
0,58 × 2,3 мм, линия 0,3 × 3 мм. RT5880 0,010" (0,254 мм), медь 35 мкм; плата 20 × 54, земля снизу (в модели — два
перекрывающихся тела меди). Патчи 2,04 / 4,31 / 5 / 4,31 / 2,04 × 4 мм, шаг 8 мм."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _p24_common as C          # noqa: E402

AID = "p24_1x5s_rt5880"
ANT = dict(
    src="Patch Antenna/24G_1x5Series_EdgeFed_RT5880.cst",
    latin="Patch24G_1x5Series_EdgeFed_RT5880",
    kind="pcb",
    name_ru="Решётка_патчей_1x5_последовательное_питание",
    material_ru="RT5880",
    pcb_material_ru="Rogers RT/duroid 5880",
    f0=24.0,
    ff_step=1,
    tol_ru="±0,02 мм",
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,          # излучение +z; ток патчей вдоль y -> E-плоскость yz
    e_name="E-плоскость (yz, вдоль линейки)", h_name="H-плоскость (xz)",
    gerber_base="ARR1X5_RT5880",
    code="GH-ARR1X5-RT",
    z_ref=50.0,                                         # у автора S11 нормирован к линии порта (51,3 Ом) -> к 50 Ом
    cst_note_ru=("S-параметры в проекте нормированы к волновому сопротивлению линии порта (51,3 Ом), как у автора "
                 "(AutoNormImpedance False); КСВН и усиление в ПАСПОРТЕ и графиках пересчитаны к 50 Ом."),
    title_ru="решётка 1×5 патчей 24 ГГц, послед. питание, RT5880",
    product_ru="Решётка 1x5 24 ГГц, RT5880",
    order_thickness_ru="0,254 мм (0,010\")",
    title_full_ru=("Линейная решётка 1×5 микрополосковых патчей 24 ГГц с последовательным питанием (series-fed) "
                   "микрополоской с торца платы, Rogers RT/duroid 5880 0,254 мм."),
    readme_ru="«24 GHz Edge-Fed 1x5 Series-Fed Array on RT5880», материал 0.01 inch Rogers RT/duroid 5880.",
)
PATCHES = ["solid4", "solid6", "solid7", "solid8", "solid9"]
f_ = C.f_
C_ZNOTE = ("Нормировка к 50 Ом. У автора S-параметры нормированы к волновому сопротивлению линии порта "
           "(AutoNormImpedance False), по CST — %s Ом. КСВН, S11, реализованное усиление и полный КПД в паспорте и на "
           "графиках пересчитаны к 50 Ом разъёма по сопротивлениям порта из результатов CST: Zвх = Zref·(1+S11)/(1−S11), "
           "Г50 = (Zвх − 50)/(Zвх + 50); в проекте RT5880 автора (сетка HexTLM) фиксированная нормировка решателем не "
           "применяется, поэтому в проекте CST (02_CST) S11 остаётся к линии порта. Линия почти 50-омная — пересчёт "
           "меняет КСВН и края полосы на доли процента.")
plot_vswr = C.plot_vswr          # 5 минимумов: подписи списком справа (у ghpkg стрелки накладываются)


def dims_pcb(P, G):
    return C.series_dims(G, AID, PATCHES)


def detail_pcb(P, G):
    """Выносной элемент А: вход — линия 50 Ом, четвертьволновый трансформатор, линия 0,3 мм к первому патчу."""
    g = C.to_g(G)
    B = C.bbs(AID)
    l50, l64, l03, p1 = B["solid11"], B["solid10"], B["solid3"], B["solid4"]
    x1, y1 = g(-1.2, l50[2])
    x2, y2 = g(1.2, p1[2] + 0.6)
    ym = lambda b: (b[2] + b[3]) / 2
    return dict(label="А", scale=(10, 1), win=(x1, y1, x2, y2), label_dxy=(-13, -4), dims=[
        (g(l50[1], l50[2]), g(l64[1], l64[2]), ("at", x2, 8), None, "v"),
        (g(l64[1], l64[2]), g(l64[1], l64[3]), ("at", x2, 8), None, "v"),
        (g(l03[1], l03[2]), g(l03[1], l03[3]), ("at", x2, 8), None, "v"),
        dict(leader=g(l50[0], ym(l50)), dx=-14, dy=6, text="ширина %s" % f_(P["Mw50"])),
        dict(leader=g(l64[0], ym(l64)), dx=-14, dy=6, text="ширина %s" % f_(P["Mw64"])),
        dict(leader=g(l03[0], ym(l03)), dx=-14, dy=6, text="ширина %s" % f_(P["Mw"])),
    ])


def notes_pcb(P, G):
    return ["Патчи по оси платы: ширина %s / %s / %s / %s / %s мм, длина %s мм, шаг %s мм; патчи соединены линиями "
            "%s × %s мм (питание по кромке, без врезок)." % (
                f_(P["w3"]), f_(P["w2"]), f_(P["w"]), f_(P["w2"]), f_(P["w3"]), f_(P["l"]), f_(P["l"] + P["dy"]),
                f_(P["Mw"]), f_(P["dy"])),
            "Вход (выносной элемент А): линия 50 Ом %s мм от нижней кромки, трансформатор %s × %s мм, линия %s × %s мм." % (
                f_(P["Mw50"]), f_(P["Mw64"]), f_(P["qw1"]), f_(P["Mw"]), f_(P["qw"])),
            "Нижний слой — сплошная медь (земля) %s × %s мм." % (f_(P["x"]), f_(P["y"] + 6))]


def order_note(G):
    return C.order_text(ANT["product_ru"], ANT["gerber_base"], G, "Rogers RT/duroid 5880",
                        feat="ширина линий 0,3 мм, длины патчей 4 мм")


def passport_extra(P, st):
    mins = st["solve2"]["mins"]
    out = [m for m in mins if not m[2]]
    extra = ""
    if out:
        extra = ("\nВНИМАНИЕ: глубокие минимумы КСВН модели лежат ВНЕ полосы 24 ГГц (%s); на 24 ГГц согласование "
                 "хуже (минимум в полосе КСВН %s). Конструкция автора не доведена до минимума КСВН на 24 ГГц — для "
                 "изделия желательна доводка (длины патчей/трансформатора)." % (
                     "; ".join("%s ГГц, КСВН %s" % (f_(a, 3), f_(b)) for a, b, c in out),
                     ", ".join(f_(b) for a, b, c in mins if c) or "—"))
    return dict(
        char=C.char_text(AID, st, extra=extra),
        assume=C.assume_text("Rogers RT5880 (lossy)", "2,2", "0,0009", "Copper (annealed), металл с потерями",
                             " Земля в модели — два перекрывающихся тела меди (y −6…42 и 0…48); в Gerber — их объединение "
                             "(сплошная медь 20 × 54 мм).\n" + C_ZNOTE % "51,3"),
        fab=C.fab_text("Rogers RT/duroid 5880", C.eps_note_rt5880(), C.tol_note(st, P["l"], "RT5880")),
    )
