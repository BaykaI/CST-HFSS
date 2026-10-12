# -*- coding: utf-8 -*-
"""24G_2x4Patch_EdgeFed_RT5880 — решётка 2x4 прямоугольных патчей 5,4 × 3,93 мм с врезным питанием, RT5880 0,254 мм.
4 столбца по x (шаг Sx = 9,2 мм), в столбце 2 патча (по y), питаемые с противоположных сторон (с меандром задержки);
параллельная схема деления с четвертьволновыми трансформаторами; вход — микрополоска 0,7 мм к верхней кромке платы
(y = +19,965), волноводный порт на торце. Плата 47,6 × 35,2 мм. E-плоскость — yz (резонансный размер l = 3,93 мм по y)."""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _arr24lib as L

ANT = dict(
    src="Patch Antenna/24G_2x4Patch_EdgeFed_RT5880.cst",
    latin="Array_2x4_24G_EdgeFed_RT5880",
    kind="pcb",
    name_ru="Решётка_патчей_2x4_торцевое_питание",
    material_ru="RT5880",
    pcb_material_ru="RT5880",
    f0=24.0,
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,
    e_name="E-плоскость (yz)", h_name="H-плоскость (xz)",
    ff_step=1,
    extra_hist=L.NORM50,      # S-параметры к 50 Ом (у автора — к линии порта)
    z_ref=50.0,               # S11, усиление, полный КПД — к 50 Ом (ghpkg; нужно для сетки HexTLM)
    dc=False,                 # кластер 08.10 без узлов (PISH-511 выключены) — локально
    gerber_base="ARR2X4_RT5880",
    code="GH-ARR24-2X4-RT",
    title_ru="решётка 2×4 патчей 24 ГГц, RT5880",
    product_ru="Решётка 2x4 24 ГГц, RT5880",
    order_thickness_ru="0,254 мм (10 mil)",
    title_full_ru=("Микрополосковая решётка 2×4 прямоугольных патчей 24 ГГц с врезным питанием и параллельной схемой "
                   "деления, вход — микрополоска с торца платы; Rogers RT/duroid 5880 0,254 мм."),
    readme_ru="«24 GHz Edge-Fed 2x4 Patch Array on RT5880», материал 0.01 inch Rogers RT/duroid 5880.",
)
CHAR = ("Высокие боковые лепестки в E-плоскости (θ ≈ ±60°) — следствие шага строк 9,2 мм ≈ 0,74λ на 24 ГГц "
        "(у автора; шаг по x тоже 9,2 мм). Для УБЛ ниже −13 дБ нужен шаг ≤ 0,6λ (≈ 7,5 мм) или амплитудное распределение.\n")
NEL = (4, 2)
TL, TR, BL = "top:solid3_3", "top:solid3", "top:solid3_1_2"
FEED = "top:solid10"
EDGE = "top"


def dims_pcb(P, G):
    return L.dims(G, TL, TR, BL, FEED, EDGE)


def notes_pcb(P, G):
    return ["Патчи %s × %s мм (8 шт.), шаг по x %s мм; врезное питание (глубина врезки %s мм)." % (
                L.f2(P["w"]), L.f2(P["l"]), L.f2(P["Sx"]), L.f2(P["depth"])),
            "Вход — микрополоска %s мм у верхней кромки под торцевой разъём (в модели — волноводный порт)." % L.f2(P["Mw50"]),
            "Нижний слой — сплошная медь (земля) на всю плату.", L.NOTE_TOL]


def passport_extra(P, st):
    return L.passport_extra(P, st, "RT5880", "Copper (annealed)", NEL, aid="arr_2x4_24_rt5880", char_extra=CHAR)


def detail_pcb(P, G):
    q = L.bb(G, "top:solid5")
    m = L.bb(G, "top:solid7_2")
    return L.detail(G, TL, BL, P["Mw81"], (10, 1), leaders=[
        ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, 14, 4, "%s × %s" % (L.f2(P["Mw57"]), L.f2(P["qw"]))),
        (m[0] + 0.15, (m[1] + m[3]) / 2, -18, -6, "меандр (задержка)")])


def order_note(G):
    return L.ORDER
