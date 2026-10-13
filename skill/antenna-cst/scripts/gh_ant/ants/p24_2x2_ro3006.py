# -*- coding: utf-8 -*-
"""24G_2x2Patch_EdgeFed_RO3006 — решётка 2×2 патчей 3,4 × 2,38 мм (шаг 6,25 мм = λ0/2 по x и y) с корпоративным
питанием: в каждом столбце верхний и нижний патчи соединены одной линией 50 Ом (0,32 мм) через врезки 0,72 × 0,9 мм,
обращённые друг к другу, с петлёй задержки 1,1 мм (фазировка встречного питания); столбцы объединены горизонтальной
линией 50 Ом с четвертьволновыми трансформаторами 35 Ом (0,6 × 1,6 мм) и вертикальной линией к торцу y = −11,25.
RO3006 0,010" (0,254 мм), медь 35 мкм; плата 16,25 × 16,25, земля снизу."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _p24_common as C          # noqa: E402

AID = "p24_2x2_ro3006"
ANT = dict(
    src="Patch Antenna/24G_2x2Patch_EdgeFed_RO3006.cst",
    latin="Patch24G_2x2_EdgeFed_RO3006",
    kind="pcb",
    name_ru="Решётка_патчей_2x2_торцевое_питание",
    material_ru="RO3006",
    pcb_material_ru="Rogers RO3006",
    f0=24.0,
    ff_step=1,
    tol_ru="±0,02 мм",
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,          # излучение +z; ток патчей вдоль y -> E-плоскость yz
    e_name="E-плоскость (yz)", h_name="H-плоскость (xz)",
    gerber_base="ARR2X2_RO3006",
    code="МГТУ.758751.016",
    title_ru="решётка 2×2 патчей 24 ГГц, RO3006",
    product_ru="Решётка 2x2 24 ГГц, RO3006",
    order_thickness_ru="0,254 мм (0,010\")",
    title_full_ru=("Решётка 2×2 микрополосковых патчей 24 ГГц с питанием микрополоской с торца платы "
                   "(корпоративная схема с трансформаторами), Rogers RO3006 0,254 мм."),
    readme_ru="«24 GHz Edge-Fed 2x2 Patch Array on RO3006», материал 0.01 inch Rogers RO3006.",
    variants=[
        dict(name="εr 6,5 (Design Dk RO3006 по Rogers)", materials={"Rogers RO3006 (lossy)": {"eps": 6.5}}),
    ],
)
f_ = C.f_
UL, UR, LL, LR = "solid4", "solid4_1", "solid4_2", "solid4_1_1"


def dims_pcb(P, G):
    g = C.to_g(G)
    B = C.bbs(AID)
    Wb, Hb = float(G["outline"][:, 0].max()), float(G["outline"][:, 1].max())
    ul, ur, lr = B[UL], B[UR], B[LR]
    D = [(g(ul[0], ul[3]), g(ul[1], ul[3]), ("at", Hb, 8), None, "h"),                # ширина патча
         ((0.0, Hb), g(ul[0], ul[3]), ("at", Hb, 18), None, "h"),                    # от края платы
         (g(ul[0], ul[3]), g(ur[0], ur[3]), ("at", Hb, 18), None, "h")]              # шаг по x
    pts = [(Wb, 0.0), g(lr[1], lr[2]), g(lr[1], lr[3]), g(ur[1], ur[2]), g(ur[1], ur[3]), (Wb, Hb)]
    for a, b in zip(pts[:-1], pts[1:]):
        D.append((a, b, ("at", Wb, 8), None, "v"))
    f8 = B["solid8"]
    D.append(dict(leader=g(f8[1], (f8[2] + f8[3]) / 2 - 2.5), dx=-10, dy=-14, text="линия 50 Ом %s" % f_(P["W_50ohm"])))
    return D


def detail_pcb(P, G):
    """Выносной элемент А: питание левого столбца — врезки, петля задержки, тройник с трансформатором 35 Ом."""
    g = C.to_g(G)
    B = C.bbs(AID)
    ul = B[UL]
    gap, ins = P["gap"], P["insert"]
    x1, y1 = g(-2.0, -6.3)
    x2, y2 = g(3.5, 0.4)
    s5, s9 = B["solid5"], B["solid9"]
    return dict(label="А", scale=(10, 1), win=(x1, y1, x2, y2), dims=[
        (g(-gap / 2, ul[2] + ins), g(gap / 2, ul[2] + ins), ("at", y2, 8), None, "h"),     # ширина врезки
        (g(-gap / 2, ul[2]), g(-gap / 2, ul[2] + ins), ("at", x1, -8), None, "v"),          # глубина врезки
        dict(leader=g(s5[0], -2.4), dx=-12, dy=-10, text="петля задержки %s" % f_(P["delay"])),
        dict(leader=g((s9[0] + s9[1]) / 2 + 0.3, s9[2]), dx=28, dy=-14, text="35 Ом %s × %s" % (f_(P["W_35ohm"]), f_(P["qw35"]))),
    ])


def notes_pcb(P, G):
    return ["Патчи %s × %s мм, шаг %s мм по x и y; врезки %s × %s мм (выносной элемент А) обращены к линии столбца." % (
                f_(P["width"]), f_(P["length"]), f_(P["half_wl"]), f_(P["gap"]), f_(P["insert"])),
            "Линии 50 Ом %s мм (изломы со срезанными углами 45°); трансформаторы 35 Ом %s × %s мм у тройников." % (
                f_(P["W_50ohm"]), f_(P["W_35ohm"]), f_(P["qw35"])),
            "Вход — линия 50 Ом по оси симметрии от нижней кромки (в модели — волноводный порт). Топология — DXF/Gerber.",
            "Нижний слой — сплошная медь (земля) 16,25 × 16,25 мм."]


def order_note(G):
    return C.order_text(ANT["product_ru"], ANT["gerber_base"], G, "Rogers RO3006")


def passport_extra(P, st):
    return dict(
        char=C.char_text(AID, st, e_word="E (yz)", h_word="H (xz)",
                         squint_why="фазовая ошибка встречного питания строк через петлю задержки",
                         extra="\nОСОБЕННОСТЬ ДН: в плоскости E луч наклонён на 4–9° к −y (к стороне входа), диаграмма "
                               "несимметрична — со стороны +y «плечо» на θ ≈ 60–80° (см. ДН_полярные). Вероятные причины — "
                               "неравные фазы строк (петля задержки) и излучение линий питания; для изделия с требованием "
                               "к симметрии луча нужна доводка фазировки."),
        assume=C.assume_text("Rogers RO3006 (lossy)", "6,15", "0,002", "Copper (pure), σ 5,96·10⁷ См/м"),
        fab=C.fab_text("Rogers RO3006", C.eps_note_ro3006(st, P["length"]), C.tol_note(st, P["length"], "RO3006")),
    )
