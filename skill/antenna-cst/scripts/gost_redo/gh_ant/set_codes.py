# -*- coding: utf-8 -*-
"""Обозначения МГТУ.ХХХХХХ.ННН (ГОСТ 2.201) для 31 пакета gh_ant: блок номеров 001–099, по порядку id плагинов.
Плата — 75875х (6-я цифра по ширине = меньшей стороне платы: 1 ≤20, 2 20–30, 3 30–50, 4 50–80, 5 80–125, 6 125–200,
7 >200 мм); металл: щелевые 464652, рупорные 464653, плоскостные 464656 (+ пластины 741124).
Пишет code="…" в плагины ants\\<id>.py и таблицу codes.json/codes.txt."""
import json
import re
from pathlib import Path

ANTS = Path(r"C:\WORK\gh_ant\ants")
HERE = Path(r"C:\WORK\gost_redo\gh_ant")
# меньшая сторона платы, мм (из sizes.py)
PCB_W = {"arr_2x4_24_ro3006": 16.1, "arr_2x4_24_rt5880": 35.2, "arr_4x4_24_ro3006": 33.3, "arr_4x4_24_rt5880": 47.6,
         "array2x2_6_edge_fr4": 65.0, "array4x4_6_edge_fr4": 125.0, "circpatch24_ro3003": 20.0,
         "monopole_1p58_edge_fr4": 63.0, "p24_1x3s_ro3006": 10.0, "p24_1x5s_ro3006": 10.0, "p24_1x5s_rt5880": 20.0,
         "p24_2x2_ro3006": 16.25, "p24_2x2_rt5880": 30.0, "patch1x2_24_rt5880": 15.0, "patch24_ro3003": 10.0,
         "patch24_ro3006": 10.0, "patch24_rt5880": 20.0, "patch_1p575_back_fr4": 80.0, "patch_1p575_cp_fr4": 80.0,
         "patch_2p4_edge_fr4": 70.0, "patch_5p8_edge_fr4": 35.0, "slot_siw_24_ro3003": 11.0, "sqpatch24_ro3003": 15.0,
         "vivaldi_24_rt5880": 13.0, "vivaldi_5p8_fr4": 53.0}
METAL = {"bullseye_10p3": "464652", "slot_grooves_9": "464652", "horn_circ_8_12": "464653",
         "horn_sq_lens1_11_15": "464653", "horn_sq_lens2_11_15": "464653", "patch_1p575_cp_air": "464656"}


def wdig(w):
    for i, lim in enumerate((20, 30, 50, 80, 125, 200), 1):
        if w <= lim + 1e-6:
            return i
    return 7


ids = sorted(p.stem for p in ANTS.glob("*.py") if not p.stem.startswith("_"))
n = 0
tab = {}
for aid in ids:
    n += 1
    if aid in PCB_W:
        kk = "75875%d" % wdig(PCB_W[aid])
        tab[aid] = dict(code="МГТУ.%s.%03d" % (kk, n), kind="плата", doc="чертёж платы, 2 листа")
    else:
        tab[aid] = dict(code="МГТУ.%s.%03d" % (METAL[aid], n), kind="антенна", doc="чертёж общего вида (ВО), 2 листа")
    if aid == "patch_1p575_cp_air":
        tab[aid]["doc"] = "чертёж общего вида (ВО), 1 лист"
        n += 1
        tab[aid]["code_gnd"] = "МГТУ.741124.%03d" % n
        n += 1
        tab[aid]["code_pat"] = "МГТУ.741124.%03d" % n
assert n <= 99
for aid, t in tab.items():
    f = ANTS / (aid + ".py")
    s = f.read_text(encoding="utf-8")
    s2, k = re.subn(r'(\n    code=)"[^"]*",', r'\1"%s",' % t["code"], s, count=1)
    assert k == 1, aid
    if "code_gnd" in t and "code_gnd=" not in s2:
        s2 = s2.replace('\n    code="%s",' % t["code"], '\n    code="%s",\n    code_gnd="%s", code_pat="%s",' % (
            t["code"], t["code_gnd"], t["code_pat"]))
    f.write_text(s2, encoding="utf-8")
(HERE / "codes.json").write_text(json.dumps(tab, ensure_ascii=False, indent=1), encoding="utf-8")
for aid, t in tab.items():
    print(aid, t["code"], t.get("code_gnd", ""), t.get("code_pat", ""))
