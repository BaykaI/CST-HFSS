# -*- coding: utf-8 -*-
"""24G_4x4Patch_EdgeFed_RO3006 — решётка 4x4 прямоугольных патчей 3,4 × 2,38 мм с врезным питанием, RO3006 0,254 мм.
Две подрешётки 2x4 (компоненты top и top1, как в 2x4), объединённые делителем; вход — микрополоска 50 Ом к правой
кромке платы (x = +16,65), волноводный порт на торце. Плата 33,3 × 33,3 мм. E-плоскость — yz (length по y)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _arr24lib as L

ANT = dict(
    src="Patch Antenna/24G_4x4Patch_EdgeFed_RO3006.cst",
    latin="Array_4x4_24G_EdgeFed_RO3006",
    kind="pcb",
    name_ru="Решётка_патчей_4x4_торцевое_питание",
    material_ru="RO3006",
    pcb_material_ru="RO3006",
    f0=24.0,
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,
    e_name="E-плоскость (yz)", h_name="H-плоскость (xz)",
    ff_step=1,
    extra_hist=L.NORM50,      # S-параметры к 50 Ом (у автора — к линии порта)
    z_ref=50.0,               # S11, усиление, полный КПД — к 50 Ом (ghpkg; нужно для сетки HexTLM)
    variants=[dict(name="εr 6,5 (design Dk RO3006 по Rogers)", hist=L.NORM50,
                   materials={"Rogers RO3006 (lossy)": {"eps": 6.5}})],
    dc=False,                 # кластер 08.10 без узлов (PISH-511 выключены) — локально
    gerber_base="ARR4X4_RO3006",
    code="GH-ARR24-4X4-R6",
    title_ru="решётка 4×4 патчей 24 ГГц, RO3006",
    product_ru="Решётка 4x4 24 ГГц, RO3006",
    order_thickness_ru="0,254 мм (10 mil)",
    title_full_ru=("Микрополосковая решётка 4×4 прямоугольных патчей 24 ГГц с врезным питанием и параллельной схемой "
                   "деления, вход — микрополоска с торца платы; Rogers RO3006 0,254 мм."),
    readme_ru="«24 GHz Edge-Fed 4x4 Patch Array on RO3006», материал 0.01 inch Rogers RO3006.",
)
CHAR = ""                         # доп. текст раздела 2 паспорта
NEL = (4, 4)
TL, TR, BL = "top:solid4_3", "top:solid4", "top:solid4_2_1"
FEED = "top1:solid14"
EDGE = "right"


def dims_pcb(P, G):
    return L.dims(G, TL, TR, BL, FEED, EDGE) + _dims_extra(G)


def notes_pcb(P, G):
    a = L.bb(G, TL)
    return ["Патчи %s × %s мм (16 шт.), шаг %s мм по x и y; питание — врезное (врезки %s мм)." % (
                L.f2(a[2] - a[0]), L.f2(a[3] - a[1]), L.f2(P["half_wl"]), L.f2(P["insert"])),
            "Вход — микрополоска %s мм у правой кромки под торцевой разъём (в модели — волноводный порт)." % L.f2(P["W_50ohm"]),
            "Нижний слой — сплошная медь (земля) на всю плату.", L.NOTE_TOL]


def passport_extra(P, st):
    return L.passport_extra(P, st, "RO3006", "Copper (pure)", NEL, aid="arr_4x4_24_ro3006", char_extra=CHAR)


def detail_pcb(P, G):
    q = L.bb(G, "top:solid12")
    return L.detail(G, TL, BL, P["W_50ohm"], (20, 1), leaders=[
        (q[0] + 0.3, q[3], 6, 20, "%s × %s (35 Ом)" % (L.f2(P["W_35ohm"]), L.f2(P["qw35"])))])


def _dims_extra(G):
    # шаг между подрешётками: низ патча 2-й строки — низ патча 3-й строки (левый столбец)
    c, r3 = L.bb(G, BL), L.bb(G, "top1:solid4_2_1")
    return [((c[0], r3[1]), (c[0], c[1]), ("at", 0, -8), None, "v")]        # в цепочке с шагом строк (_arr24lib)


def order_note(G):
    return L.ORDER
