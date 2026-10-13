# -*- coding: utf-8 -*-
"""1.575G_Patch_BackFed_FR4 — квадратный патч (линейная поляризация) с питанием снизу коаксиальным штырём.
FR4 2 мм (εr 4,3, tgδ 0,025), медь 35 мкм (в модели — PEC); плата 80 × 80, сплошная земля снизу с окном ⌀3 под штырь.
Штырь ⌀1,3 в точке (0; p = 8) от центра патча; коаксиал 1,3/4,4 PTFE (≈ SMA) длиной 5 мм снизу, порт — на его торце.
Тела коаксиала (solid5–7) — не плата: исключены из Gerber (pcb_skip)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kdext  # noqa: E402

ANT = dict(
    src="Patch Antenna/1.575G_Patch_BackFed_FR4.cst",
    latin="Patch_1p575G_BackFed_FR4",
    kind="pcb",
    name_ru="Патч_питание_снизу",
    material_ru="FR4",
    pcb_material_ru="FR4",
    f0=1.575,
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,          # штырь на оси y -> E ∥ y -> E-плоскость yz
    e_name="E-плоскость (yz)", h_name="H-плоскость (xz)",
    pcb_skip=["component1:solid5", "component1:solid6", "component1:solid7"],
    gerber_base="PATCH1575",
    code="МГТУ.758754.022",
    title_ru="патч 1,575 ГГц, питание снизу, FR4",
    product_ru="Патч 1,575 ГГц, FR4 2 мм",
    title_full_ru=("Микрополосковая антенна (квадратный патч, линейная поляризация) 1,575 ГГц (GPS L1) с питанием снизу "
                   "коаксиальным штырём, FR4 2 мм."),
    readme_ru="«1.575 GHz Back-Fed Patch Antenna on FR4», материал 2 mm FR4 with 1 oz copper.",
    variants=[
        dict(name="εr 4,5 (типично для FR4 Резонита)", materials={"FR-4 (lossy)": {"eps": 4.5}}),
        dict(name="εr 4,6", materials={"FR-4 (lossy)": {"eps": 4.6}}),
    ],
)
G_ = _kdext.install()
_f = _kdext.f_


def dims_pcb(P, G):
    return _kdext.patch_dims(P, G, chamfer=False)


def notes_pcb(P, G):
    return _kdext.patch_notes(P, G, chamfer=False)


def passport_extra(P, st):
    A = _kdext.cur_A()
    return dict(
        char=_kdext.f0_warning(A, st, "Для GPS L1 (1,57542 ГГц) патч укоротить ≈ на 1 % (≈ 0,4 мм по стороне; с учётом "
                                      "реальной εr FR4 4,5 — ≈ на 2 %) или подобрать по пробной плате."),
        assume=_kdext.backfed_assume(P),
        fab=_kdext.backfed_fab(P, st, cp=False),
    )
