# -*- coding: utf-8 -*-
"""Дополнительные характеристики по готовым результатам -> итог/extra62.json:
  "xp":  кроссполяризация (Людвиг-3, x) всех решёток матрицы: максимум кросс-составляющей в верхней полусфере и в пределах
         главного лепестка (область −10 дБ вокруг максимума) относительно максимума ко-пол., дБ; КПД (излучения, полный);
  "emb": ДН излучателей в составе решётки по покомпонентным расчётам: КНД в E/H/D-сечениях для каждого порта,
         КПД возбуждения порта 1 − Σ|S_mn|², разброс по порту (центр/край/угол)."""
import json
import os

import numpy as np

from synth import Array, TH, PH, PHr, SIN, DA, FR

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
D2 = json.load(open(os.path.join(HERE, "article", "data2.json"), encoding="utf-8"))
CASES = (("bs", ""), ("E20", "_E20"), ("H20", "_H20"), ("D20", "_D20"))
TH_, PH_ = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")


def pats(Et, Ep):
    Eco = Et * np.sin(PH_) + Ep * np.cos(PH_)
    Ecr = Et * np.cos(PH_) - Ep * np.sin(PH_)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    P = (U * SIN).sum() * DA
    return (10 * np.log10(4 * np.pi * abs(Eco) ** 2 / P + 1e-30), 10 * np.log10(4 * np.pi * abs(Ecr) ** 2 / P + 1e-30))


def load(name, f):
    S = json.load(open(os.path.join(W, name + "_out", "summary.json"), encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    return Et, Ep


def xp_of(name, f):
    Dco, Dcr = pats(*load(name, f))
    up = TH <= 90
    pk = Dco[up].max()
    main = Dco[up] >= pk - 10
    return float(Dcr[up].max() - pk), float(Dcr[up][main].max() - pk)


out = {"xp": {}, "emb": {}}
for d in D2["designs"]:
    k, base = d["key"], d["base"]
    r = {}
    for c, suf in CASES:
        if not os.path.exists(os.path.join(W, base + suf + "_out", "summary.json")):
            continue
        v = [xp_of(base + suf, f) for f in FR]
        r[c] = {"xp_all": max(x[0] for x in v), "xp_main": max(x[1] for x in v)}
    out["xp"][k] = r
    print(k, base, " ".join("%s %.1f/%.1f" % (c, v["xp_all"], v["xp_main"]) for c, v in r.items()), flush=True)
for s1 in ("s1_S", "s1_SL16", "opt_e1_026", "opt_s1_024"):
    if os.path.exists(os.path.join(W, s1 + "_out", "summary.json")):
        v = [xp_of(s1, f) for f in FR]
        out["xp"][s1] = {"bs": {"xp_all": max(x[0] for x in v), "xp_main": max(x[1] for x in v)}}
        print(s1, out["xp"][s1])

PP = {"C3": "pp_g25_d8_S", "C5": "pp_g36_d8_S", "B3": "pp_g25_d6p8_S", "B4": "pp_g32_d6p8_S", "C1": "pp_p20_d8_S",
      "D3": "pp_g25_d7_S", "C′3": "pp_g25_d8_SL16", "D′3": "pp_g25_d7_SL16", "B′3": "pp_g25_d6p8_SL16", "G3": "pp_g25_d8_E1"}
for k, pp in PP.items():
    if not os.path.exists(os.path.join(W, pp + "_out", "summary.json")):
        continue
    A = Array(pp)
    eta = 1 - (abs(A.S) ** 2).sum(axis=1)                 # (f, n): доля мощности, не вернувшаяся в порты
    rec = {"pos": A.pos.tolist(), "eta": eta.mean(0).tolist(), "cuts": {}}
    for f in FR:
        Et, Ep = A.E[f]
        cuts = []
        for n in range(A.N):
            Dco, _ = pats(Et[n], Ep[n])
            c = {}
            for nm, phc in (("H", 0), ("E", 90), ("D", 45)):
                ip, io = int(round(phc / 3)) % len(PH), int(round((phc + 180) / 3)) % len(PH)
                c[nm] = np.r_[Dco[::-1, io][:-1][-90:], Dco[:91, ip]].round(2).tolist()     # θ от −90 до 90
            cuts.append(c)
        rec["cuts"][f] = cuts
    out["emb"][k] = rec
    x = np.arange(-90, 91)
    c34 = rec["cuts"]["34"]
    for nm in ("E", "H"):
        for th in (0, -30, -45, 45):
            vals = [c[nm][th + 90] + 10 * np.log10(max(e, 1e-6)) for c, e in zip(c34, rec["eta"])]
            print(k, nm, th, "G_emb %.1f…%.1f (разброс %.1f дБ)" % (min(vals), max(vals), max(vals) - min(vals)))
json.dump(out, open(os.path.join(HERE, "итог", "extra62.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("готово")
