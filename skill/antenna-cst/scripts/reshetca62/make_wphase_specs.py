# -*- coding: utf-8 -*-
"""Спецификации полноволновой проверки фазовых решений wide_phase_new: полином r²+r⁴ (wp), робастный (wr), свободный (wf, B4)."""
import json
from synth import Array
ARR = {"C3": "pp_g25_d8_S", "B4": "pp_g32_d6p8_S", "C1": "pp_p20_d8_S"}
TPL = {"C3": "v_C3_wf_phase", "C1": "v_C1_wf_phase", "B4": "v_B4_w1_phase"}
JOBS = [("C3", "wp", "anal"), ("C1", "wp", "anal"), ("B4", "wp", "anal"), ("C3", "wr", "freer_s3"),
        ("B4", "wr", "freer_s3"), ("B4", "wf", "free_s1")]
q = []
for k, tag, src in JOBS:
    d = json.load(open("итог/wphase_%s_%s.json" % (k, src), encoding="utf-8"))
    ph = d["fam"]["полином r²+r⁴"]["ph"] if src == "anal" else d["best"]["ph"]
    pos = Array(ARR[k]).pos
    idx = {(round(x, 2), round(y, 2)): i for i, (x, y) in enumerate(pos[:, :2])}
    s = json.load(open("specs/%s.json" % TPL[k], encoding="utf-8"))
    s["layout"] = [[p[0], p[1], 1.0, round(float(ph[idx[(round(p[0], 2), round(p[1], 2))]]), 1)] for p in s["layout"]]
    s["sym"] = "none"
    s["name"] = "v_%s_%s_phase" % (k, tag)
    json.dump(s, open("specs/%s.json" % s["name"], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    q.append(s["name"])
open("queue_wp.txt", "w", newline="\n").write("\n".join(q) + "\n")
print(q)
