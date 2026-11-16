# -*- coding: utf-8 -*-
"""Допуски итогового варианта: по одному отклонению (±) и Монте-Карло (равномерно в пределах допуска).
  tol.py final.json tag [nmc=30]"""
import json
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\bilet15")
import dplib as dl

P0 = dict(dl.DEFAULT)
P0.update(json.load(open(sys.argv[1], encoding="utf-8"))["P"])
TAG = sys.argv[2]
NMC = int(sys.argv[3]) if len(sys.argv) > 3 else 30
# допуск, связанные параметры (одинаковое отклонение)
TOL = [("εᵣ плат патчей ±0,05", ["epsb"], 0.05),
       ("εᵣ платы питания ±0,05", ["epsf"], 0.05),
       ("толщина плат патчей ±0,05 мм", ["tb1", "tb2"], 0.05),
       ("h1 (стойки) ±0,2 мм", ["h1"], 0.2),
       ("h2 (стойки) ±0,2 мм", ["h2"], 0.2),
       ("патчи ±0,1 мм", ["Ly1", "Ly2", "Wx1", "Wx2"], 0.1),
       ("щель Ls ±0,1 мм", ["Ls"], 0.1),
       ("щель Ws ±0,05 мм", ["Ws"], 0.05),
       ("шлейф Lst ±0,1 мм", ["Lst"], 0.1),
       ("ширины линии и цепи ±0,05 мм", ["w", "w1", "w2", "wt"], 0.05),
       ("плата питания hf ±0,04 мм", ["hf"], 0.04),
       ("сдвиг верхнего патча по y ±0,5 мм", ["yu"], 0.5),
       ("сдвиг щели по y ±0,2 мм", ["ys"], 0.2)]
if P0.get("feed") == "ms":          # две платы FR4 с полосковой запиткой
    TOL = [("εᵣ платы 1 (FR4) ±0,1", ["eps1"], 0.1),
           ("εᵣ платы 2 (FR4) ±0,1", ["epsb"], 0.1),
           ("εᵣ обеих плат ±0,2", ["eps1", "epsb"], 0.2),
           ("толщина платы 1 ±0,15 мм", ["h1"], 0.15),
           ("толщина платы 2 ±0,1 мм", ["tb2", "h2"], 0.1),
           ("воздушный зазор (стойки) ±0,2 мм", ["h2"], 0.2),
           ("патчи ±0,1 мм", ["Ly1", "Ly2", "Wx1", "Wx2"], 0.1),
           ("ширины линии и цепи ±0,05 мм", ["w", "w1", "w2"], 0.05),
           ("вставка ±0,1 мм", ["ins"], 0.1),
           ("сдвиг верхней платы по y ±0,5 мм", ["yu"], 0.5)]
FB = np.linspace(1.365, 1.635, 55)
de = dl.start_de()
res = {"nominal": None, "one": [], "mc": []}


def ev(P, tag):
    dl.run(de, P, tag, mesh="tdm3", log=lambda *a: None)
    d = np.load(dl.ROOT / "runs" / tag / "data.npz")
    g = np.interp(FB, d["f"], np.abs(d["s11"]))
    return float(((1 + g) / (1 - g)).max())


res["nominal"] = ev(P0, TAG + "_nom")
print("номинал", res["nominal"], flush=True)
for name, keys, dv in TOL:
    row = [name]
    for sgn in (-1, 1):
        P = dict(P0)
        for k in keys:
            P[k] = P0[k] + sgn * dv
        v = ev(P, "%s_%s%s" % (TAG, keys[0], "m" if sgn < 0 else "p"))
        row.append(v)
    res["one"].append(row)
    print(row, flush=True)
    json.dump(res, open(dl.ROOT / ("%s.json" % TAG), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
rng = np.random.default_rng(15)
for i in range(NMC):
    P = dict(P0)
    for name, keys, dv in TOL:
        if "обеих" in name:
            continue
        if len(keys) > 1 and keys[0] in ("w", "tb1", "tb2", "eps1"):
            u = rng.uniform(-dv, dv)
            for k in keys:
                P[k] = P0[k] + u
        else:
            for k in keys:
                P[k] = P0[k] + rng.uniform(-dv, dv)
    v = ev(P, "%s_mc%02d" % (TAG, i))
    res["mc"].append(v)
    print("mc", i, v, flush=True)
    json.dump(res, open(dl.ROOT / ("%s.json" % TAG), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("итог", res["nominal"], max(max(r[1:]) for r in res["one"]), max(res["mc"]))
