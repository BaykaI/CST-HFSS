# -*- coding: utf-8 -*-
import itertools, sys
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
import sur
M = sur.build()
print("параметры:", {p: [round(x[0], 2) for x in l] for p, l in M[4].items()})
grid = dict(L=[33.0, 33.5, 34.0, 34.5, 34.9, 35.4], lg=[30.6, 32.6, 34.6, 36.6, 38.6], rg=[20.8, 21.8, 22.8, 23.8, 24.8], ra=[24.0, 24.5, 25.0, 25.5, 26.0] if "ra" in M[4] else [25.0],
            la=[11.8, 12.4, 13.0] if "la" in M[4] else [12.4], W=[8.8, 11.0] if "W" in M[4] else [8.8])
if "ra" in M[4] and len(M[4]["ra"]) == 1: grid["ra"] = [24.0, 24.5, 25.0]
res = []
for vals in itertools.product(*grid.values()):
    P = dict(zip(grid.keys(), vals))
    d = sur.summ(*sur.predict(M, P))
    # цель: полоса K<=1,4 (горб <= 1,33 с запасом), КЭ245 >= 0,85, полоса КЭ >= 70 с центром около 2,45
    if d["hump"] > 1.33 or d["kmax"] > 1.30 or not d["be"]: continue
    score = min(d["w14"], 360) + 1.0 * min(d["we"], 100) + 200 * min(d["e245"] - 0.85, 0.05) + 300 * min(d["emin"] - 0.6, 0.1) - 2.0 * abs((d["be"][0] + d["be"][1]) / 2 - 2.455) * 1e3
    res.append((score, P, d))
res.sort(key=lambda x: -x[0])
for sc, P, d in res[:14]:
    print("%.0f" % sc, " ".join("%s=%g" % kv for kv in P.items()), "|", sur.fmt(d))
