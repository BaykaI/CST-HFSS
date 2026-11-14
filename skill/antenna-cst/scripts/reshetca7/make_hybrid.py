# -*- coding: utf-8 -*-
"""Гибридные решётки (шаг 7,2 мм) для покомпонентного расчёта:
  pp_hA_d7p2 — крест 20 из конусных + углы 2×2 с головкой (36 элементов);
  pp_hB_d7p2 — крест 20, центр 2×2 с головкой, плечи конусные (20 элементов)."""
import json
import sys

sys.argv = [sys.argv[0], "cone"]
import opt_rad as OR  # noqa: E402

d = 7.2
best = {f: json.load(open(r"work\opt_%s.json" % f, encoding="utf-8"))["best"][0] for f in ("cone", "dome")}
EL = {"K": OR.elem(best["cone"], "cone"), "D": OR.elem(best["dome"], "dome")}
g = [(k - 2.5) * d for k in range(6)]
q = []
for name, rule in (("pp_hA_d7p2", "A"), ("pp_hB_d7p2", "B")):
    L, T = [], []
    for x in g:
        for y in g:
            incross = min(abs(x), abs(y)) < d
            if rule == "B" and not incross:
                continue
            if rule == "A":
                t = "K" if incross else "D"
            else:
                t = "D" if (abs(x) < d and abs(y) < d) else "K"
            L.append([round(x, 4), round(y, 4), 1.0])
            T.append(t)
    s = {"name": name, "layout": L, "etype": T, "elems": EL, "elem": EL["K"], "metal": "plate_tubes", "plate_t": 2.0,
         "plate_margin": 3.0, "mesh": 12, "sym": "none", "eps": 2.4, "tand": 0.0055, "fr": [33, 34, 35],
         "matrix": {"layout": "hyb" + rule, "pitch": d, "elem": "KD"},
         "exc_ports": [i for i, (x, y, _) in enumerate(L, 1) if x > -1e-6 and y > -1e-6]}
    json.dump(s, open(r"specs\%s.json" % name, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    q.append(name)
    print(name, len(L), "элементов,", T.count("D"), "с головкой, портов четверти", len(s["exc_ports"]))
open("queue_hyb.txt", "w", newline="\n").write("pp_hB_d7p2\npp_hA_d7p2\n")
