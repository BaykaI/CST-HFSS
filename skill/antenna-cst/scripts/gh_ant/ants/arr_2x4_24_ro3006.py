# -*- coding: utf-8 -*-
"""24G_2x4Patch_EdgeFed_RO3006 — решётка 2x4 прямоугольных патчей с врезным питанием, RO3006 0,254 мм.
4 столбца по x (шаг half_wl = 6,1 мм), в столбце 2 патча (по y), питаемые с противоположных сторон; параллельная
схема деления микрополосками; вход — микрополоска 50 Ом к нижней кромке платы (y = −11,1), волноводный порт на торце.
Плата 28,3 × 16,1 мм. E-плоскость — yz (резонансный размер патча length = 2,38 мм по y)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _arr24lib as L

ANT = dict(
    src="Patch Antenna/24G_2x4Patch_EdgeFed_RO3006.cst",
    latin="Array_2x4_24G_EdgeFed_RO3006",
    kind="pcb",
    name_ru="Решётка_патчей_2x4_торцевое_питание",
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
    dc=False,                 # кластер 08.10 без узлов (PISH-511 выключены): задание 27519 ждало 40 мин — локально
    gerber_base="ARR2X4_RO3006",
    code="МГТУ.758751.001",
    title_ru="решётка 2×4 патчей 24 ГГц, RO3006",
    product_ru="Решётка 2x4 24 ГГц, RO3006",
    order_thickness_ru="0,254 мм (10 mil)",
    title_full_ru=("Микрополосковая решётка 2×4 прямоугольных патчей 24 ГГц с врезным питанием и параллельной схемой "
                   "деления, вход — микрополоска с торца платы; Rogers RO3006 0,254 мм."),
    readme_ru="«24 GHz Edge-Fed 2x4 Patch Array on RO3006», материал 0.01 inch Rogers RO3006.",
)
CHAR = ""                         # доп. текст раздела 2 паспорта
NEL = (4, 2)
TL, TR, BL = "top:solid4_3", "top:solid4", "top:solid4_2_1"     # левый верхний патч, его сосед справа, патч под ним
FEED = "top:solid8"                                               # входная микрополоска к кромке платы


EDGE = "bottom"


def dims_pcb(P, G):
    return L.dims(G, TL, TR, BL, FEED, EDGE)


def notes_pcb(P, G):
    a = L.bb(G, TL)
    return ["Патчи %s × %s мм (8 шт.), шаг по x %s мм; питание — врезное (врезки %s мм)." % (
                L.f2(a[2] - a[0]), L.f2(a[3] - a[1]), L.f2(P["half_wl"]), L.f2(P["insert"])),
            "Вход — микрополоска %s мм у нижней кромки под торцевой разъём (в модели — волноводный порт)." % L.f2(P["W_50ohm"]),
            "Нижний слой — сплошная медь (земля) на всю плату.", L.NOTE_TOL]


def passport_extra(P, st):
    return L.passport_extra(P, st, "RO3006", "Copper (pure)", NEL, aid="arr_2x4_24_ro3006", char_extra=CHAR)


def detail_pcb(P, G):
    q = L.bb(G, "top:solid12")
    return L.detail(G, TL, BL, P["W_50ohm"], (20, 1), leaders=[
        (q[0] + 0.3, q[3], 6, 20, "%s × %s (35 Ом)" % (L.f2(P["W_35ohm"]), L.f2(P["qw35"])))])


def order_note(G):
    return L.ORDER
