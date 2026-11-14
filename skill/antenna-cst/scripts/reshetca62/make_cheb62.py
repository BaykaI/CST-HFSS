# -*- coding: utf-8 -*-
"""Классические законы табл. IV (Чебышёв 20/30 дБ, Тейлор 25 дБ, биномиальный; у креста ещё Чебышёв 35 дБ)
по амплитудам из итог/laws_<k>.json -> specs/v_<k>_<tag><case>.json, queue_cheb62.txt"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SP, IT = os.path.join(HERE, "specs"), os.path.join(HERE, "итог")
BASE = {"C3": "g25_d8_S", "C5": "g36_d8_S", "B3": "g25_d6p8_S", "B4": "g32_d6p8_S", "C1": "p20_d8_S"}
LAWS = {"dc20": "Дольф-Чебышёв 20 дБ (разд.)", "dc30": "Дольф-Чебышёв 30 дБ (разд.)", "ty25": "Тейлор nbar=3, 25 дБ (разд.)",
        "bin": "биномиальный (разд.)", "dc35": "Дольф-Чебышёв 35 дБ (разд.)"}
CASES = ("", "_E20", "_H20", "_D20")
q = []
for tag in ("dc20", "dc30", "ty25", "bin", "dc35"):
    for k, base in BASE.items():
        if tag == "dc35" and k != "C1":
            continue
        L = json.load(open(os.path.join(IT, "laws_%s.json" % k), encoding="utf-8"))
        r = next(r for r in L["laws"] if r["name"] == LAWS[tag])
        idx = {(round(x, 3), round(y, 3)): i for i, (x, y) in enumerate(L["pos"])}
        for c in CASES:
            d = json.load(open(os.path.join(SP, base + c + ".json"), encoding="utf-8"))
            d["name"] = "v_%s_%s%s" % (k, tag, c)
            d["layout"] = [[p[0], p[1], round(float(r["amp"][idx[(round(p[0], 3), round(p[1], 3))]]), 4)] + list(p[3:]) for p in d["layout"]]
            d["verify"] = True
            json.dump(d, open(os.path.join(SP, d["name"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
            q.append(d["name"])
open(os.path.join(HERE, "queue_cheb62.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(q) + "\n")
print(len(q))
