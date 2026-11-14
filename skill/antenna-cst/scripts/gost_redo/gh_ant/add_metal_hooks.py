# -*- coding: utf-8 -*-
"""Дописывает в металлические плагины gh_ant блок для чертежей по ЕСКД (ghpkg.drawings_metal):
ANT['parts_ru'] (составные части общего вида), rough_metal(P) (шероховатость тракта), tt_metal(P) (ТТ из паспорта).
Повторный запуск не дублирует блок (метка MARK)."""
from pathlib import Path

ANTS = Path(r"C:\WORK\gh_ant\ants")
MARK = "# ---- чертежи по ЕСКД (ghpkg.drawings_metal)"

LENS = '''

{mark}: составные части общего вида (ГОСТ 2.109), шероховатость тракта (ГОСТ 2.309),
# ТТ из паспорта (раздел 4). parts_ru: tip — точка выноски (u, v), dxy — смещение полки, мм листа.
_DIEL = "диэлектрик εr 2,4, tgδ ≤ 1·10⁻³"
ANT["parts_ru"] = [
    dict(name="Корпус рупора", solids=["component1:solid9"], mat="metal"),
    dict(name="Обойма линзы", solids=["component1:solid17"], mat="metal"),
    dict(name="Волновод 14,5 × 14,5", solids=["{wg}"], mat="metal"),
    dict(name="Линза с согласующим слоем", solids=["component1:solid15", "{ml}"], mat=_DIEL, tip=(119.0, 18.0)),
]


def rough_metal(P):
    """Ra 1,6 — внутренняя поверхность пирамиды (знак внутри полости, на выноске от стенки)."""
    u = 92.0
    return [((u, 7.25 + (30.5 - 7.25) * (u - 30) / 80), -4, -24, "Ra 1,6")]


def tt_metal(P):
    return ["Линза и согласующий слой — одна деталь из диэлектрика εr ≈ 2,4, tgδ ≤ 1·10⁻³ (напр. Rexolite 1422 — "
            "профиль пересчитать под реальную εr); допуск профиля линзы ±0,1, согласующего слоя ±0,05.",
            "Обойму линзы допускается делать толще наружу; внутренний размер 61 × 61 сохранить."]
'''

HORN = '''

{mark}: составные части общего вида (ГОСТ 2.109), шероховатость тракта (ГОСТ 2.309),
# ТТ из паспорта (раздел 4).
ANT["parts_ru"] = [
    dict(name="Конус ⌀25 → ⌀153,8", solids=["component1:solid3"], mat="metal"),
    dict(name="Переход WR-90 → ⌀25", solids=["component1:solid5"], mat="metal"),
    dict(name="Волновод WR-90", solids=["component1:solid4"], mat="metal"),
]


def rough_metal(P):
    """Ra 1,6 — внутренняя поверхность конуса (знак внутри раскрыва, на выноске от стенки)."""
    u = 0.6 * P["h"]
    return [((u, RT + (RA - RT) * u / P["h"]), -6, -22, "Ra 1,6")]


def tt_metal(P):
    return ["Предельные отклонения внутренних размеров: волновод WR-90 и переход ±0,05, конус ±0,2.",
            "Конус и переход допускается изготавливать раздельно со стыком в плоскости z = 0 (горловина ⌀25): стык — "
            "без ступеньки и зазора."]
'''

BULL = '''

{mark}: составные части общего вида (ГОСТ 2.109), шероховатость (ГОСТ 2.309),
# ТТ из паспорта (раздел 4). parts_ru: tip — точка выноски (u, v), dxy — смещение полки, мм листа.
ANT["parts_ru"] = [
    dict(name="Диск с щелью и канавками", solids=["component1:solid1"], mat="metal", tip=(-30.97, 6.0), dxy=(-16, 24)),
    dict(name="Волновод WR-90", solids=["component2:waveguide"], mat="metal", tip=(-6.08, -6.0), dxy=(-24, 3)),
]


def rough_metal(P):
    """Ra 1,6 — дно канавки 2 слева от щели (знак над диском)."""
    s2, per, gw, dp, t = P["slit_width"] / 2, P["period"], P["gro_width"], P["deep"], P["thick"]
    return [((-(s2 + 2 * per - gw / 2), t - dp), -8, 30, "Ra 1,6")]


def tt_metal(P):
    return ["Предельные отклонения: щель %s ±0,02 × %s ±0,02, толщина диска %s ±0,03, глубина и радиусы канавок ±0,05."
            % (_f(P["width"]), _f(P["slit_width"]), _f(P["thick"])),
            "Щель — электроэрозия; скругления углов щели сдвигают резонанс — проверять пробным образцом."]
'''

SLOT = '''

{mark}: составные части общего вида (ГОСТ 2.109), шероховатость (ГОСТ 2.309),
# ТТ из паспорта (раздел 4). parts_ru: tip — точка выноски (u, v), dxy — смещение полки, мм листа.
ANT["parts_ru"] = [
    dict(name="Экран с щелью и канавками", solids=["component1:solid1"], mat="metal", tip=(-35.1, 9.0), dxy=(-16, 22)),
    dict(name="Волновод WR-90", solids=["component1:solid4"], mat="metal", tip=(6.08, -15.0), dxy=(16, -9)),
]


def rough_metal(P):
    """Ra 1,6 — дно третьей канавки справа от щели (знак над экраном)."""
    per, w, dp, t = P["period"], P["width"], P["deep"], P["thick"]
    return [((3 * per - w / 2, t - dp), -8, 30, "Ra 1,6")]


def tt_metal(P):
    return ["Предельные отклонения: длина щели %s ±0,02, ширина щели 2 ±0,02, толщина экрана %s ±0,05, глубина канавок "
            "%s ±0,05." % (_f(P["slitwidth"]), _f(P["thick"]), _f(P["deep"])),
            "Покрытие — химическое никелирование или серебрение; допускается без покрытия (алюминий с хроматированием)."]
'''

JOBS = {"horn_sq_lens1_11_15.py": LENS.format(mark=MARK, wg="component2:solid21", ml="component1:solid18"),
        "horn_sq_lens2_11_15.py": LENS.format(mark=MARK, wg="component2:solid23", ml="component2:solid21"),
        "horn_circ_8_12.py": HORN.format(mark=MARK),
        "bullseye_10p3.py": BULL.format(mark=MARK),
        "slot_grooves_9.py": SLOT.format(mark=MARK)}
for fn, block in JOBS.items():
    p = ANTS / fn
    s = p.read_text(encoding="utf-8")
    if MARK in s:
        s = s[:s.index("\n\n" + MARK)] if ("\n\n" + MARK) in s else s[:s.index(MARK)]
    p.write_text(s.rstrip("\n") + "\n" + block, encoding="utf-8")
    print(fn, "ok")
