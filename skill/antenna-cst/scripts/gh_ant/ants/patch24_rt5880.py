# -*- coding: utf-8 -*-
"""24G_Patch_EdgeFed_RT5880 — прямоугольный патч 5,7 × 3,9 мм с врезным питанием микрополоской 0,3 мм с торца платы.
Rogers RT/duroid 5880 0,254 мм, медь 35 мкм; плата 20 × 20 мм, сплошная земля. Порт — волноводный на торце y = −10."""
import importlib.util as _iu
import os as _os
_s = _iu.spec_from_file_location("_patch24_common", _os.path.join(_os.path.dirname(__file__), "_patch24_common.py"))
C = _iu.module_from_spec(_s); _s.loader.exec_module(C)

ZLINE = 80.7                    # волновое сопротивление линии у порта по CST (Port Information), Ом

ANT = dict(
    src="Patch Antenna/24G_Patch_EdgeFed_RT5880.cst",
    latin="Patch_24G_EdgeFed_RT5880",
    kind="pcb",
    name_ru="Патч_торцевое_питание",
    material_ru="RT5880",
    pcb_material_ru="Rogers RT5880",
    f0=24.0,
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,
    e_name="E-плоскость (yz)", h_name="H-плоскость (xz)",
    gerber_base="P24_RT5880",
    code="МГТУ.758751.021",
    title_ru="патч 24 ГГц, торцевое питание, RT5880",
    product_ru="Патч 24 ГГц, RT5880",
    order_thickness_ru="0,254 мм (0,010\")",
    title_full_ru="Микрополосковая антенна (прямоугольный патч) 24 ГГц с врезным питанием микрополоской с торца платы, "
                  "Rogers RT/duroid 5880 0,254 мм.",
    readme_ru="«24 GHz Edge-Fed Patch Antenna on RT5880», материал 0.01 inch Rogers RT/duroid 5880.",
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

_g = lambda P: (P["w"], P["l"], P["Mw81"], P["Mw81"] + 0.8, P["depth"])


def dims_pcb(P, G):
    return C.rect_patch(P, G, *_g(P))[0]


def detail_pcb(P, G):
    return C.rect_patch(P, G, *_g(P))[1]


def notes_pcb(P, G):
    w, l, mw, gp, ins = _g(P)
    # 14.11.2026: размеры, заданные на поле листа 2, из ТТ убраны (замечание рецензента 13.11.2026: ТТ не дублируют поле)
    return ["Линия в вырезе врезки — по его центру.",
            "Микрополоска от нижней кромки — под торцевой разъём (в модели — волноводный порт).",
            "Нижний слой — сплошная медь (земля) %s × %s мм." % (C.f(P["x"]), C.f(P["y"])), C.NOTE_TOL]


def passport_extra(P, st):
    return C.passport(P, st, "RT5880", P["T"], P["MT"] * 1000, P["x"], P["y"], P["Mw81"], zline=ZLINE, native=False, aid="patch24_rt5880",
                      var_note=C.var_summary(st))


plot_vswr = C.plot_vswr      # свои графики: подпись полосы в легенде, усиление и КПД на разных панелях
plot_gain = C.plot_gain
plot_polar = C.plot_polar    # уровни колец ДН — в заголовке, не поверх кривых
order_note = C.order_note    # ЗАКАЗ_README: без маски, ENIG/иммерсионное серебро, травление ±0,02 мм
