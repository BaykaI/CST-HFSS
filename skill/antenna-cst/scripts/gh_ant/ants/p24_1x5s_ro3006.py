# -*- coding: utf-8 -*-
"""24G_1x5Series_EdgeFed_RO3006 — линейка из 5 патчей с последовательным питанием (series-fed) вдоль y, питание
микрополоской 50 Ом (0,32 мм) с торца платы y = 0. RO3006 0,010" (0,254 мм), медь 35 мкм; плата 10 × 30,32, земля снизу.
Патчи 1,43 / 3,02 / 3,5 / 3,02 / 1,43 × 2,48 мм (амплитудное спадание к краям), врезки 0,72 × 0,34 мм с нижней кромки."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _p24_common as C          # noqa: E402

AID = "p24_1x5s_ro3006"
ANT = dict(
    src="Patch Antenna/24G_1x5Series_EdgeFed_RO3006.cst",
    latin="Patch24G_1x5Series_EdgeFed_RO3006",
    kind="pcb",
    name_ru="Решётка_патчей_1x5_последовательное_питание",
    material_ru="RO3006",
    pcb_material_ru="Rogers RO3006",
    f0=24.0,
    ff_step=1,
    tol_ru="±0,02 мм",
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,          # излучение +z; ток патчей вдоль y -> E-плоскость yz
    e_name="E-плоскость (yz, вдоль линейки)", h_name="H-плоскость (xz)",
    gerber_base="ARR1X5_RO3006",
    code="МГТУ.758751.014",
    title_ru="решётка 1×5 патчей 24 ГГц, послед. питание, RO3006",
    product_ru="Решётка 1x5 24 ГГц, RO3006",
    order_thickness_ru="0,254 мм (0,010\")",
    title_full_ru=("Линейная решётка 1×5 микрополосковых патчей 24 ГГц с последовательным питанием (series-fed) "
                   "микрополоской с торца платы, Rogers RO3006 0,254 мм."),
    readme_ru="«24 GHz Edge-Fed 1x5 Series-Fed Array on RO3006», материал 0.01 inch Rogers RO3006.",
    variants=[
        dict(name="εr 6,5 (Design Dk RO3006 по Rogers)", materials={"Rogers RO3006 (lossy)": {"eps": 6.5}}),
    ],
)
PATCHES = ["solid4", "solid6", "solid8", "solid10", "solid12"]
f_ = C.f_


def dims_pcb(P, G):
    return C.series_dims(G, AID, PATCHES)


def detail_pcb(P, G):
    """Выносной элемент А: врезка нижнего патча и линия питания."""
    return C.inset_detail(G, AID, "solid4", "solid3", P["gap"], P["insert"])


def notes_pcb(P, G):
    return ["Патчи по оси платы: ширина %s / %s / %s / %s / %s мм, длина %s мм, шаг %s мм; линии между патчами %s мм." % (
                f_(P["W3"]), f_(P["W2"]), f_(P["W1"]), f_(P["W2"]), f_(P["W3"]), f_(P["length"]),
                f_(P["length"] + P["inter"]), f_(P["Wantenna"])),
            "Врезки у нижней кромки всех патчей одинаковые: %s × %s мм (выносной элемент А)." % (f_(P["gap"]), f_(P["insert"])),
            "Линия питания 50 Ом %s мм от нижней кромки платы — под торцевой разъём (в модели — волноводный порт)." % f_(P["W_50ohm"]),
            "Нижний слой — сплошная медь (земля) %s × %s мм." % (f_(P["S_x"]), f_(P["S_y"]))]


def order_note(G):
    return C.order_text(ANT["product_ru"], ANT["gerber_base"], G, "Rogers RO3006")


def passport_extra(P, st):
    return dict(
        char=C.char_text(AID, st),
        assume=C.assume_text("Rogers RO3006 (lossy)", "6,15", "0,002", "Copper (pure), σ 5,96·10⁷ См/м"),
        fab=C.fab_text("Rogers RO3006", C.eps_note_ro3006(st, P["length"]), C.tol_note(st, P["length"], "RO3006")),
    )
