# -*- coding: utf-8 -*-
"""24G_SquarePatch_EdgeFed_RO3003 — квадратный патч 3,48 × 3,48 мм с врезным питанием микрополоской 0,58 мм (50 Ом)
с торца платы. Rogers RO3003 0,254 мм, медь 35 мкм; плата 15 × 15 мм, сплошная земля. Порт — волноводный на торце y = −7,5."""
import importlib.util as _iu
import os as _os
_s = _iu.spec_from_file_location("_patch24_common", _os.path.join(_os.path.dirname(__file__), "_patch24_common.py"))
C = _iu.module_from_spec(_s); _s.loader.exec_module(C)

ZLINE = 50.3                    # волновое сопротивление линии у порта по CST (Port Information), Ом

ANT = dict(
    src="Patch Antenna/24G_SquarePatch_EdgeFed_RO3003.cst",
    latin="SquarePatch_24G_EdgeFed_RO3003",
    kind="pcb",
    name_ru="Патч_квадратный_торцевое_питание",
    material_ru="RO3003",
    pcb_material_ru="Rogers RO3003",
    f0=24.0,
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,          # излучение +z; питание вдоль y -> E-плоскость yz
    e_name="E-плоскость (yz)", h_name="H-плоскость (xz)",
    gerber_base="SQP24_RO3003",
    code="МГТУ.758751.031",
    title_ru="квадратный патч 24 ГГц, торцевое питание, RO3003",
    product_ru="Квадратный патч 24 ГГц, RO3003",
    order_thickness_ru="0,254 мм (0,010\")",
    title_full_ru="Микрополосковая антенна (квадратный патч) 24 ГГц с врезным питанием микрополоской 50 Ом с торца платы, "
                  "Rogers RO3003 0,254 мм.",
    readme_ru="«24 GHz Edge-Fed Square Patch Antenna on RO3003», материал 0.01 inch Rogers RO3003.",
    extra_hist=C.NORM50,                                # S-параметры к 50 Ом (у автора — к линии порта)
    z_ref=50.0,                                         # S11, усиление, полный КПД — к 50 Ом (ghpkg)
    cst_note_ru=("S-параметры в проекте — к 50 Ом (пункт истории «gh: S-parameters normalized to fixed 50 Ohm»). "
                 "Реализованное усиление в окне Farfield CST — относительно линии порта (≈ %s Ом); в ПАСПОРТ.txt и "
                 "04_Характеристики оно и полный КПД пересчитаны к 50 Ом." % str(ZLINE).replace(".", ",")),
    variants=[
        C.V("εr 3,04 (верхний допуск RO3003)", materials={"Rogers RO3003 (lossy)": {"eps": 3.04}}),
        C.V("медь 18 мкм (½ oz)", params={"M_thick": 0.018}),
    ],
)

_g = lambda P: (P["length"], P["length"], P["W_50ohm"], P["W_50ohm"] + 0.4, P["insert"])


def dims_pcb(P, G):
    return C.rect_patch(P, G, *_g(P))[0]


def detail_pcb(P, G):
    return C.rect_patch(P, G, *_g(P))[1]


def notes_pcb(P, G):
    w, l, mw, gp, ins = _g(P)
    return ["Квадратный патч %s × %s мм по центру платы; вырез врезки %s × %s мм, линия %s мм в нём по центру." % (
                C.f(w), C.f(l), C.f(gp), C.f(ins), C.f(mw)),
            "Микрополоска 50 Ом от нижней кромки — под торцевой разъём (в модели — волноводный порт).",
            "Нижний слой — сплошная медь (земля) %s × %s мм." % (C.f(P["S_x"]), C.f(P["S_y"])), C.NOTE_TOL]


def passport_extra(P, st):
    return C.passport(P, st, "RO3003", P["S_thick"], P["M_thick"] * 1000, P["S_x"], P["S_y"], P["W_50ohm"], zline=ZLINE, aid="sqpatch24_ro3003",
                      var_note=C.var_summary(st))


plot_vswr = C.plot_vswr      # свои графики: подпись полосы в легенде, усиление и КПД на разных панелях
plot_gain = C.plot_gain
plot_polar = C.plot_polar    # уровни колец ДН — в заголовке, не поверх кривых
order_note = C.order_note    # ЗАКАЗ_README: без маски, ENIG/иммерсионное серебро, травление ±0,02 мм
