# -*- coding: utf-8 -*-
"""Спецификации полноволновой проверки всего, что в статье получено расчётом по ДН излучателей:
табл. IV (p = 0,6; лучшее; равномерное; у крестов ещё плечо 1/0,5/0,36) × 4 направления луча, рис. 8 (пьедестал 0…1 через 0,1,
кроме уже посчитанных 0,4/0,6/1) × 4 направления, табл. V (15 решений, луч по нормали, амплитуды + фазы).
Амплитуды подставляются в шаблонные спецификации тех же решёток (фазы отклонения луча берутся из шаблона).
-> specs/v_*.json, queue_verify.txt (сначала табл. IV и V, потом перебор пьедестала)."""
import glob
import json
import os

import numpy as np

from laws import cosn_ped

HERE = os.path.dirname(os.path.abspath(__file__))
SP = os.path.join(HERE, "specs")
IT = os.path.join(HERE, "итог")
BASE = {"C3": ("g25_d8_S", 8.0), "C5": ("g36_d8_S", 8.0), "A3": ("g25_d8_E1", 8.0), "C1": ("p20_d8_S", 8.0), "A1": ("p20_d8_E1", 8.0),
        "B3": ("g25_d6p8_S", 6.8), "B4": ("g32_d6p8_S", 6.8)}
CASES = ("", "_E20", "_H20", "_D20")
SL = json.load(open(os.path.join(IT, "simple_laws.json"), encoding="utf-8"))


def load(name):
    return json.load(open(os.path.join(SP, name + ".json"), encoding="utf-8"))


def write(name, tpl, amp, ph=None):
    d = json.loads(json.dumps(tpl))
    d["name"] = name
    lay = []
    for i, p in enumerate(d["layout"]):
        row = [p[0], p[1], round(float(amp[i]), 4)]
        if ph is not None:
            row.append(round(float(ph[i]), 3))
        elif len(p) > 3:
            row.append(p[3])
        lay.append(row)
    d["layout"] = lay
    d["verify"] = True
    json.dump(d, open(os.path.join(SP, name + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
    return name


def best_amp(k):
    """Амплитуды «лучшего» распределения табл. IV: квадраты - макс. КНД при худшем УБЛ ≤ p0,4; кресты - мин. УБЛ при КНД ≥ p0,4 − 1."""
    L = json.load(open(os.path.join(IT, "laws_%s.json" % k), encoding="utf-8"))
    P = json.load(open(os.path.join(IT, "pareto_%s.json" % k), encoding="utf-8"))
    pts = [(f["Dbs"], f["worst"], f["amp"]) for f in P["front"]] + [(r["Dbs"], r["worst"], r["amp"]) for r in L["laws"] if r["vswr"] < 1.5]
    d04, w04 = SL[k]["cos² 0,4 (статья)"][:2]
    if k in ("C1", "A1"):
        cand = [p for p in pts if p[0] >= d04 - 1.0]
        return min(cand, key=lambda p: p[1]), L["pos"]
    cand = [p for p in pts if p[1] <= w04 + 0.05]
    return max(cand, key=lambda p: p[0]), L["pos"]


def reorder(amp, pos_from, lay_to):
    """Переставить амплитуды из порядка pos_from в порядок шаблона lay_to (по координатам)."""
    idx = {(round(x, 3), round(y, 3)): i for i, (x, y) in enumerate(pos_from)}
    return [amp[idx[(round(p[0], 3), round(p[1], 3))]] for p in lay_to]


q1, q2 = [], []
# ---------------- табл. IV и рис. 8
for k, (base, d) in BASE.items():
    if k not in SL:                # A-раскрывы в статью не входят
        continue
    tpls = {c: load(base + c) for c in CASES}
    pos = np.array([p[:2] for p in tpls[""]["layout"]])
    dist = {"p06": cosn_ped(pos, d, p=0.6, n=2), "uni": np.ones(len(pos))}
    b, bpos = best_amp(k)
    dist["best"] = reorder(b[2], bpos, tpls[""]["layout"])
    if k in ("C1", "A1"):
        dist["arm"] = [{4.0: 1.0, 12.0: 0.5, 20.0: 0.36}[round(max(abs(x), abs(y)), 1)] for x, y in pos]
    for tag, amp in dist.items():
        for c in CASES:
            q1.append(write("v_%s_%s%s" % (k, tag, c), tpls[c], amp))
    for p in (0.0, 0.1, 0.2, 0.3, 0.5, 0.7, 0.8, 0.9):
        amp = cosn_ped(pos, d, p=p, n=2)
        for c in CASES:
            q2.append(write("v_%s_p%02d%s" % (k, round(p * 10), c), tpls[c], amp))
# ---------------- табл. V: лучшие решения обеих серий, луч по нормали
WS = json.load(open(os.path.join(IT, "wide_summary.json"), encoding="utf-8"))
W3 = json.load(open(os.path.join(IT, "wide3_summary.json"), encoding="utf-8"))
for k in ("C3", "B4", "C1"):
    tpl = load(BASE[k][0])
    for ser, src in (("1", WS[k]["best"]), ("2", W3[k]["new"])):
        for mode in ("amp", "phase", "both"):
            r = src.get(mode)
            if not r:
                continue
            sol = json.load(open(os.path.join(IT, r["file"]), encoding="utf-8"))
            amp = reorder(sol["amp"], sol["pos"], tpl["layout"])
            ph = reorder(sol["ph"], sol["pos"], tpl["layout"])
            q1.append(write("v_%s_w%s_%s" % (k, ser, mode), tpl, amp, ph))
open(os.path.join(HERE, "queue_verify.txt"), "w", encoding="utf-8", newline="\n").write("\n".join(q1 + q2) + "\n")
print("спецификаций: табл. IV/V %d, перебор пьедестала %d" % (len(q1), len(q2)))
