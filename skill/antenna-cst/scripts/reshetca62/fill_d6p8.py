# -*- coding: utf-8 -*-
"""Шаг 6,8 мм вместо 6,5 мм (наружный диаметр трубки волновода 6,6 мм, шаг должен быть больше): матрица 5 расстановок ×
(Т, ТУ) × 4 луча -> queue_d6p8.txt и покомпонентные расчёты -> queue_pp68.txt (те же спецификации, что для 6,5 мм,
с координатами, пересчитанными пропорционально шагу)."""
import json

from layouts import scan_specs

D0, D1 = 6.5, 6.8


def load(n):
    return json.load(open("specs/%s.json" % n, encoding="utf-8"))


def scaled(src, dst):
    s = load(src)
    s["name"] = dst
    s["layout"] = [[round(p[0] * D1 / D0, 4), round(p[1] * D1 / D0, 4)] + list(p[2:]) for p in s["layout"]]
    if "matrix" in s:
        s["matrix"]["pitch"] = D1
    json.dump(s, open("specs/%s.json" % dst, "w", encoding="utf-8"), indent=1)
    return dst


q = []
for el in ("S", "SL16"):
    for kind in ("p20T", "g21", "g25", "g32", "g36"):
        b = scaled("%s_d6p5_%s" % (kind, el), "%s_d6p8_%s" % (kind, el))
        q.append(b)
        q += scan_specs(b)
order = {"": 0, "_E20": 1, "_H20": 1, "_D20": 2}
q.sort(key=lambda n: order[next((s for s in ("_E20", "_H20", "_D20") if n.endswith(s)), "")])
open("queue_d6p8.txt", "w", encoding="utf-8", newline="\n").write("\n".join(q) + "\n")
pp = [scaled(n, n.replace("d6p5", "d6p8")) for n in ("pp_g25_d6p5_S", "pp_g32_d6p5_S", "pp_g25_d6p5_SL16")]
open("queue_pp68.txt", "w", encoding="utf-8", newline="\n").write("\n".join(pp) + "\n")
print(len(q), pp)
