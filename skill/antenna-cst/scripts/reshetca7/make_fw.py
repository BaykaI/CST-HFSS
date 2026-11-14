# -*- coding: utf-8 -*-
"""Полноволновая проверка выбранных вариантов (одновременное возбуждение всех портов, амплитуды равные).
  python make_fw.py  -> specs/fw_*.json, queue_fw.txt, итог/fw_plan.json
Узкий луч: отклонение на границу найденного сектора в E и H.
Широкий луч: лучшее допустимое фазовое распределение по нормали; для сектора Θ — отклонение на 0 и Θ в E и H."""
import json
import os

import numpy as np

from synth import steer

PLANES = {"E": 90.0, "H": 0.0, "D": 45.0}
NARROW = ["pp_g32_d7p2_K", "pp_g21_d7p2_K", "pp_g25_d8_K", "pp_g32_d7p2_U", "pp_g32_d8_K"]
WIDE0 = ["pp_g21_d7p2_K", "pp_g32_d7p2_K", "pp_g36_d7p2_K", "pp_g32_d8_K"]
WIDES = [("pp_g36_d7p2_K", "10"), ("pp_g21_d7p2_K", "30"), ("pp_g21_d7p2_K", "20")]


def base(pp, name, layout_ph, sym="none"):
    s = json.load(open(os.path.join("specs", pp + ".json"), encoding="utf-8"))
    for k in ("exc_ports", "matrix"):
        s.pop(k, None)
    s["name"] = name
    s["sym"] = sym
    s["fr"] = [33, 34, 35]
    pos = {(round(x, 3), round(y, 3)): i for i, (x, y, *_) in enumerate(s["layout"])}
    s["layout"] = [[x, y, 1.0, round(float(layout_ph[pos[(round(x, 3), round(y, 3))]]), 2)] for x, y, *_ in s["layout"]]
    json.dump(s, open(os.path.join("specs", name + ".json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return name


def ph_from(aw):
    return np.degrees(np.angle(aw))


q, plan = [], {}
for pp in NARROW:
    S = json.load(open(os.path.join("итог", "scan_%s.json" % pp), encoding="utf-8"))
    pos = np.array(S["pos"])
    for pl in ("E", "H"):
        th = S["narrow"][pl]["sector"]
        for t in sorted({th, th + 2}):                    # граница сектора и следующий угол (уже за ним)
            aw = steer(pos, np.ones(len(pos)), float(t), PLANES[pl])
            # порядок специфики совпадает с порядком портов покомпонентного расчёта (pos)
            nm = "fw_%s_n%s%d" % (pp[3:], pl, t)
            q.append(base(pp, nm, ph_from(aw), sym="x" if pl == "E" and False else "none"))
            plan[nm] = {"pp": pp, "kind": "narrow", "plane": pl, "th0": t, "model_worst": next(
                r["worst"] for r in S["narrow"][pl]["rows"] if r["th0"] == t)}
for pp in WIDE0:
    best = None
    for fn in os.listdir("итог"):
        if fn.startswith("wphase_%s_" % pp):
            d = json.load(open(os.path.join("итог", fn), encoding="utf-8"))
            cands = list(d["fam"].items()) if "fam" in d else [("подбор", d["best"])]
            for nm_, v in cands:
                if v["ok"] and (best is None or v["W"] > best[1]["W"]):
                    best = (nm_, v)
    S = json.load(open(os.path.join("итог", "scan_%s.json" % pp), encoding="utf-8"))
    nm = "fw_%s_w0" % pp[3:]
    q.append(base(pp, nm, best[1]["ph"]))
    plan[nm] = {"pp": pp, "kind": "wide0", "method": best[0], "model_W": best[1]["W"], "model_D0": best[1]["D0"]}
for pp, T in WIDES:
    w = json.load(open(os.path.join("итог", "wscan_%s.json" % pp), encoding="utf-8"))[T]
    ok = [(k, v) for k, v in w.items() if v and v["ok"]]
    if not ok:
        continue
    meth, v = max(ok, key=lambda kv: kv[1]["W"])
    S = json.load(open(os.path.join("итог", "scan_%s.json" % pp), encoding="utf-8"))
    pos = np.array(S["pos"])
    aw0 = np.exp(1j * np.radians(v["ph"]))
    for pl in ("E", "H"):
        for t in (0.0, float(T)):
            if t == 0 and pl == "H":
                continue
            nm = "fw_%s_s%s_%s%d" % (pp[3:], T, pl, t)
            q.append(base(pp, nm, ph_from(steer(pos, aw0, t, PLANES[pl]))))
            plan[nm] = {"pp": pp, "kind": "widescan", "Theta": float(T), "plane": pl, "th0": t, "method": meth, "model_W": v["W"]}
open("queue_fw.txt", "w", newline="\n").write("\n".join(q) + "\n")
json.dump(plan, open(os.path.join("итог", "fw_plan.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(q), "расчётов")
