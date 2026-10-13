# -*- coding: utf-8 -*-
"""24G_Patch_EdgeFed_RO3006 — прямоугольный патч 3,4 × 2,38 мм с врезным питанием микрополоской 0,32 мм с торца платы.
Rogers RO3006 0,254 мм, медь 35 мкм; плата 10 × 10 мм, сплошная земля. Порт — волноводный на торце y = −5."""
import importlib.util as _iu
import os as _os
_s = _iu.spec_from_file_location("_patch24_common", _os.path.join(_os.path.dirname(__file__), "_patch24_common.py"))
C = _iu.module_from_spec(_s); _s.loader.exec_module(C)

ZLINE = 50.2                    # волновое сопротивление линии у порта по CST (Port Information), Ом
LTUNE = 2.30                    # длина патча для εr 6,5 (design Dk) — вариант подстройки

ANT = dict(
    src="Patch Antenna/24G_Patch_EdgeFed_RO3006.cst",
    latin="Patch_24G_EdgeFed_RO3006",
    kind="pcb",
    name_ru="Патч_торцевое_питание",
    material_ru="RO3006",
    pcb_material_ru="Rogers RO3006",
    f0=24.0,
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,
    e_name="E-плоскость (yz)", h_name="H-плоскость (xz)",
    gerber_base="P24_RO3006",
    code="МГТУ.758751.020",
    title_ru="патч 24 ГГц, торцевое питание, RO3006",
    product_ru="Патч 24 ГГц, RO3006",
    order_thickness_ru="0,254 мм (0,010\")",
    title_full_ru="Микрополосковая антенна (прямоугольный патч) 24 ГГц с врезным питанием микрополоской с торца платы, "
                  "Rogers RO3006 0,254 мм.",
    readme_ru="«24 GHz Edge-Fed Patch Antenna on RO3006», материал 0.01 inch Rogers RO3006.",
    extra_hist=C.NORM50,                                # S-параметры к 50 Ом (у автора — к линии порта)
    z_ref=50.0,                                         # S11, усиление, полный КПД — к 50 Ом (ghpkg)
    cst_note_ru=("S-параметры в проекте — к 50 Ом (пункт истории «gh: S-parameters normalized to fixed 50 Ohm»). "
                 "Реализованное усиление в окне Farfield CST — относительно линии порта (≈ %s Ом); в ПАСПОРТ.txt и "
                 "04_Характеристики оно и полный КПД пересчитаны к 50 Ом." % str(ZLINE).replace(".", ",")),
    variants=[
        C.V("εr 6,5 (design Dk RO3006 по Rogers)", materials={"Rogers RO3006 (lossy)": {"eps": 6.5}}),
        C.V("εr 6,30 (верхний допуск 6,15 ± 0,15)", materials={"Rogers RO3006 (lossy)": {"eps": 6.3}}),
        C.V("медь 18 мкм (½ oz)", params={"M_thick": 0.018}),
        C.V("εr 6,5 и длина патча %s мм (подстройка)" % C.f(LTUNE), materials={"Rogers RO3006 (lossy)": {"eps": 6.5}},
            params={"length": LTUNE}),
    ],
)

_g = lambda P: (P["width"], P["length"], P["Wantenna"], P["gap"], P["insert"])


def dims_pcb(P, G):
    return C.rect_patch(P, G, *_g(P))[0]


def detail_pcb(P, G):
    return C.rect_patch(P, G, *_g(P))[1]


def notes_pcb(P, G):
    return ["Патч %s × %s мм по центру платы; вырез врезки %s × %s мм, линия %s мм в нём по центру." % (
                C.f(P["width"]), C.f(P["length"]), C.f(P["gap"]), C.f(P["insert"]), C.f(P["Wantenna"])),
            "Микрополоска от нижней кромки — под торцевой разъём (в модели — волноводный порт).",
            "Нижний слой — сплошная медь (земля) %s × %s мм." % (C.f(P["S_x"]), C.f(P["S_y"])), C.NOTE_TOL]


def passport_extra(P, st):
    return C.passport(P, st, "RO3006", P["S_thick"], P["M_thick"] * 1000, P["S_x"], P["S_y"], P["Wantenna"], zline=ZLINE, aid="patch24_ro3006",
                      var_note=C.var_summary(st),
                      extra_fab=_fab_note(st))


def _fab_note(st):
    find = lambda pre: ([v for v in st.get("variants", []) if v["name"].startswith(pre)] or [None])[0]
    t = ("ВНИМАНИЕ: в модели εr 6,15 (номинал RO3006, «process Dk»), а Rogers для расчёта антенн рекомендует «design Dk» "
         "6,5. Патч на RO3006 очень чувствителен к εr: ")
    a, b = find("εr 6,5 ("), find("εr 6,30")
    if a and b and a["band"] and b["band"]:
        t += ("по расчёту при εr 6,5 полоса уходит на %s–%s ГГц (КСВН на 24 ГГц — %s), при εr 6,30 — %s–%s ГГц "
              "(КСВН на 24 ГГц — %s). " % (C.f(a["band"][0], 2), C.f(a["band"][1], 2), C.f(a["v_f0"], 1),
                                          C.f(b["band"][0], 2), C.f(b["band"][1], 2), C.f(b["v_f0"], 1)))
    c = [v for v in st.get("variants", []) if "подстройка" in v["name"]]
    if c and c[0]["band"]:
        t += ("Если реальная εr ≈ 6,5, длину патча (размер 2,38 по y) уменьшить до %s мм: по расчёту полоса %s–%s ГГц, "
              "КСВН на 24 ГГц — %s (остальные размеры — без изменений). " % (
                  C.f(LTUNE), C.f(c[0]["band"][0], 2), C.f(c[0]["band"][1], 2), C.f(c[0]["v_f0"], 2)))
    return t + "Перед партией — обязательно пробная плата из той же партии ламината и при необходимости подрезка длины патча."


plot_vswr = C.plot_vswr      # свои графики: подпись полосы в легенде, усиление и КПД на разных панелях
plot_gain = C.plot_gain
plot_polar = C.plot_polar    # уровни колец ДН — в заголовке, не поверх кривых
order_note = C.order_note    # ЗАКАЗ_README: без маски, ENIG/иммерсионное серебро, травление ±0,02 мм
