# -*- coding: utf-8 -*-
"""Обработка вариантов A/B: КНД/КУ, ко-/кросс-поляризация (Людвиг-3, опорная y), УБЛ, ширина луча, активный КСВН портов."""
import json
import re
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

ru = lambda s: s.replace(".", ",")
COMMA = FuncFormatter(lambda x, p: ru("%g" % round(x, 6)))
BASE = r"C:\Users\koste\HFSS\reshetca2_review\run"
TH = np.arange(0, 181, 1.0)
PH = np.arange(0, 360, 3.0)
res = {}
for var in sys.argv[1:]:
    S = json.load(open("%s/%s_out/summary.json" % (BASE, var), encoding="utf-8"))
    R = {"ff": {}, "vswr": {}}
    eff = {}
    for it, d in S["s"].items():
        if isinstance(d, dict) and "Efficiencies" in it:
            key = "rad" if "Rad." in it else "tot"
            for x, y in zip(d["x"], d["y"]):
                eff.setdefault("%g" % x, {})[key] = complex(*y).real
    for f, v in sorted(S["ff"].items(), key=lambda kv: float(kv[0])):
        a = np.loadtxt(v["file"])
        Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
        Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
        th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
        Eco = Et * np.sin(ph) + Ep * np.cos(ph)          # Людвиг-3, опорная поляризация y
        Ecr = Et * np.cos(ph) - Ep * np.sin(ph)
        U = abs(Et) ** 2 + abs(Ep) ** 2
        dO = np.sin(th) * np.radians(1.0) * np.radians(3.0)
        Prad = (U * dO).sum()
        Dco = 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / Prad + 1e-30)
        Dcr = 10 * np.log10(4 * np.pi * abs(Ecr) ** 2 / Prad + 1e-30)
        Dtot = 10 * np.log10(4 * np.pi * U / Prad + 1e-30)
        loss = v["D0"] - v["RG0"]                       # дБ: КНД -> реализованное усиление (рассогласование + потери)
        e = eff.get("%g" % float(f), {"rad": float("nan"), "tot": float("nan")})
        rec = {"D0": float(Dtot[0, 0]), "Dco0": float(Dco[0, 0]), "Dcr0": float(Dcr[0, 0]), "eff_rad": e["rad"], "eff_tot": e["tot"],
               "RGco0": float(Dco[0, 0] + 10 * np.log10(e["tot"])), "cuts": {}}
        imax = np.unravel_index(np.argmax(Dco), Dco.shape)
        rec["Dco_max"] = float(Dco[imax])
        rec["max_dir"] = (float(TH[imax[0]]), float(PH[imax[1]]))
        rec["XPD_max"] = float(Dcr[TH <= 60].max() - Dco[imax])   # худшая кросс-поляризация в |θ| ≤ 60° относительно максимума
        for phc in (0, 45, 90):
            ip = int(round(phc / 3)) % len(PH)
            io = int(round((phc + 180) / 3)) % len(PH)
            x = np.r_[-TH[::-1][:-1], TH]
            yco = np.r_[Dco[::-1, io][:-1], Dco[:, ip]]
            ycr = np.r_[Dcr[::-1, io][:-1], Dcr[:, ip]]
            k0 = np.argmax(yco)
            g = yco - yco[k0]
            j = k0
            while j > 0 and g[j] > -3:
                j -= 1
            k = k0
            while k < len(g) - 1 and g[k] > -3:
                k += 1
            l_, r_ = j, k
            while l_ > 0 and g[l_ - 1] < g[l_]:
                l_ -= 1
            while r_ < len(g) - 1 and g[r_ + 1] < g[r_]:
                r_ += 1
            side = np.r_[g[:l_], g[r_ + 1:]]
            fw = (abs(x) <= 90)
            sel = np.zeros_like(fw)
            sel[:l_] = True
            sel[r_ + 1:] = True
            rec["cuts"][phc] = {"x": x.tolist(), "co": yco.tolist(), "cr": ycr.tolist(), "hpbw": float(x[k] - x[j]),
                                "sll": float(g[sel & fw].max()) if (sel & fw).any() else None}
        R["ff"][f] = rec
    for it, d in S["s"].items():
        if isinstance(d, dict) and re.search(r"S-Parameters\\S(\d+),", it):
            p = int(re.search(r"S-Parameters\\S(\d+),", it).group(1))
            x = np.array(d["x"])
            g = np.abs([complex(*z) for z in d["y"]])
            R["vswr"][p] = {"f": x.tolist(), "v": ((1 + g) / (1 - np.minimum(g, 0.999))).tolist()}
    res[var] = R
    print("=== вариант", var)
    for f, r in R["ff"].items():
        c = r["cuts"]
        print("  %s ГГц: КНД %.2f (ко-пол. %.2f) дБи, КПД изл./полн. %.3f/%.3f, реализ. КУ ко-пол. %.2f дБи | кросс по оси %.1f дБи, "
              "худш. кросс (θ≤60°) %+.1f дБ | луч %s | ширина 0/45/90: %.0f/%.0f/%.0f° | УБЛ 0/45/90: %.1f/%.1f/%.1f дБ" % (
                  f, r["D0"], r["Dco0"], r["eff_rad"], r["eff_tot"], r["RGco0"], r["Dcr0"], r["XPD_max"], r["max_dir"], c[0]["hpbw"], c[45]["hpbw"],
                  c[90]["hpbw"], c[0]["sll"], c[45]["sll"], c[90]["sll"]))
    if R["vswr"]:
        print("  активный КСВН, макс. в 32–35 ГГц по портам:",
              " ".join("%d:%.2f" % (p, max(R["vswr"][p]["v"][i] for i, fx in enumerate(R["vswr"][p]["f"]) if 32 <= fx <= 35)) for p in sorted(R["vswr"])))
json.dump(res, open(BASE + "/analysis.json", "w"))
