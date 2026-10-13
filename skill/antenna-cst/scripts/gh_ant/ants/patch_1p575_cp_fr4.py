# -*- coding: utf-8 -*-
"""1.575G_CircularlyPolarizedPatch_BackFed_FR4 — квадратный патч круговой поляризации (срезаны два противоположных
угла) с питанием снизу коаксиальным штырём. FR4 2 мм (εr 4,3, tgδ 0,025), медь 35 мкм (в модели PEC), плата 80 × 80,
земля снизу с окном ⌀3. Штырь ⌀1,3 в точке (0; p = 11); коаксиал 1,3/4,4 PTFE длиной 5 мм снизу, порт на торце.
Тела коаксиала (solid5–7) исключены из Gerber (pcb_skip). Круговая поляризация — _kdext (cp=True)."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _kdext  # noqa: E402

ANT = dict(
    src="Patch Antenna/1.575G_CircularlyPolarizedPatch_BackFed_FR4.cst",
    latin="Patch_CP_1p575G_BackFed_FR4",
    kind="pcb",
    name_ru="Патч_КП_срезанные_углы_питание_снизу",
    material_ru="FR4",
    pcb_material_ru="FR4",
    f0=1.575,
    axis=(0, 0, 1), phi0=(1, 0, 0), e_phi=90,
    e_name="Сечение yz (φ = 90°)", h_name="Сечение xz (φ = 0°)",
    cp=True, n_gain=11,
    ff_array_off=True,               # у автора последним в истории FarfieldArray .UseArray TRUE (5 элементов через 160 мм) — отключаем
    pcb_skip=["component1:solid5", "component1:solid6", "component1:solid7"],
    vswr_list_from=1,
    gerber_base="PATCHCP1575",
    code="МГТУ.758754.026",
    title_ru="патч КП 1,575 ГГц, питание снизу, FR4",
    product_ru="Патч КП 1,575 ГГц, FR4 2 мм",
    title_full_ru=("Микрополосковая антенна круговой поляризации 1,575 ГГц (GPS L1): квадратный патч со срезанными "
                   "противоположными углами, питание снизу коаксиальным штырём, FR4 2 мм."),
    readme_ru="«1.575 GHz Back-Fed Circularly-Polarized Patch Antenna on FR4», материал 2 mm FR4 with 1 oz copper.",
    variants=[
        dict(name="εr 4,5 (типично для FR4 Резонита)", materials={"FR-4 (lossy)": {"eps": 4.5}}),
        dict(name="εr 4,6", materials={"FR-4 (lossy)": {"eps": 4.6}}),
    ],
)
G_ = _kdext.install()
_f = _kdext.f_


def dims_pcb(P, G):
    return _kdext.patch_dims(P, G, chamfer=True)


def notes_pcb(P, G):
    return _kdext.patch_notes(P, G, chamfer=True)


def passport_extra(P, st):
    G = _kdext._G
    txt, S = _kdext.cp_text(G, _kdext.cur_A(), st)
    return dict(
        char=txt,
        assume=_kdext.backfed_assume(P) + (" Круговая поляризация получена срезом двух противоположных углов патча "
                                           "(катет %s мм) — одна точка питания, без гибрида." % _f(2 * P["cut"])),
        fab=_kdext.backfed_fab(P, st, cp=True),
    )
