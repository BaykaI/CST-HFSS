# -*- coding: utf-8 -*-
"""Данные для страницы-статьи: все варианты -> article\\data.json (метрики, сечения ДН, КСВН, раскладки)."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, r"C:\Users\koste\HFSS\reshetca2_review")
from metrics import W, TH, PH, metrics, beam2d, vs_stats  # noqa: E402

OUT = r"C:\Users\koste\HFSS\reshetca2_review\article"
os.makedirs(OUT, exist_ok=True)
DES = [
    ("ref", "p20_d8_tubes_closed_m12", "«Плюс» статьи, модель исправлена", "статья", 8.0, "исходный (гильза ⌀7,2)", "трубки + кольца"),
    ("A1", "p20_d8_E1", "«Плюс» 20", "A", 8.0, "E1 (подстроенный, ⌀7,2)", "плита"),
    ("A2", "g21_d8_E1", "5×5 без углов", "A", 8.0, "E1 (подстроенный, ⌀7,2)", "плита"),
    ("A3", "g25_d8_E1", "5×5", "A", 8.0, "E1 (подстроенный, ⌀7,2)", "плита"),
    ("A4", "g32_d8_E1", "6×6 без углов", "A", 8.0, "E1 (подстроенный, ⌀7,2)", "плита"),
    ("B1", "p20_d6p5_S", "«Плюс» 20", "B", 6.5, "S (тонкий, ⌀5,8)", "плита"),
    ("B2", "g25_d6p5_S", "5×5", "B", 6.5, "S (тонкий, ⌀5,8)", "плита"),
    ("B3", "g32_d6p5_S", "6×6 без углов", "B", 6.5, "S (тонкий, ⌀5,8)", "плита"),
    ("B4", "g36_d6p5_S", "6×6", "B", 6.5, "S (тонкий, ⌀5,8)", "плита"),
    ("B3s", "g32_d6p5_SL16", "6×6 без углов, стержень 16 мм", "B", 6.5, "S, стержень 16 мм", "плита"),
]
CASES = [("bs", ""), ("E20", "_E20"), ("H20", "_H20"), ("D20", "_D20")]
FR = ("33", "34", "35")


def cut(name, f, phc):
    S = json.load(open("%s/%s_out/summary.json" % (W, name), encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    D = 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)
    ip = int(round(phc / 3)) % len(PH)
    io = int(round((phc + 180) / 3)) % len(PH)
    y = np.r_[D[::-1, io][:-1], D[:, ip]]
    x = np.r_[-TH[::-1][:-1], TH]
    sel = abs(x) <= 90
    return [round(float(v), 2) for v in np.maximum(y[sel], -40)]


out = {"designs": [], "x": list(range(-90, 91))}
for key, base, title, grp, d, elem, metal in DES:
    rec = {"key": key, "base": base, "title": title, "group": grp, "pitch": d, "elem": elem, "metal": metal, "cases": {}}
    m0 = metrics(base)
    S = json.load(open("%s/%s_out/summary.json" % (W, base), encoding="utf-8"))
    rec["layout"] = [p[:3] for p in S["spec"]["layout"]]
    rec["N"] = m0["N"]
    rec["footprint"] = [round(v, 1) for v in m0["footprint"]]
    rec["height"] = round(max(dd[4] for dd in S["spec"]["elem"]["diel"]), 1)
    for cname, suf in CASES:
        n = base + suf
        if not os.path.exists("%s/%s_out/summary.json" % (W, n)):
            continue
        o = metrics(n)
        c = {"f": {}}
        for f in FR:
            b = beam2d(n, f)
            eff = o["ff"][f]["eff_tot"]
            phc = {"bs": 0, "E20": 90, "H20": 0, "D20": 45}[cname]
            c["f"][f] = {"D": round(b["Dmax"], 2), "RG": round(b["Dmax"] + 10 * np.log10(eff), 2), "th": b["th"], "ph": b["ph"],
                         "hpbw": b["hpbw"], "sll": round(b["sll"], 1), "sll_at": b["sll_at"], "eff": round(eff, 3),
                         "cut": cut(n, f, phc), "cut90": cut(n, f, 90) if cname == "bs" else None}
        vw, vm = vs_stats(o, 33, 35)
        c["vswr_max"] = round(vw, 2)
        c["vswr_med"] = round(vm, 2)
        if cname == "bs":
            fx = np.array(next(iter(o["vswr"].values()))["f"])
            sel = (fx >= 32) & (fx <= 35)
            c["vswr_curves"] = {"f": [round(float(v), 3) for v in fx[sel][::4]],
                                "v": [[round(float(v), 3) for v in np.array(dd["v"])[sel][::4]] for p, dd in sorted(o["vswr"].items())]}
        rec["cases"][cname] = c
    out["designs"].append(rec)
    print(key, base, list(rec["cases"]))
# шаг «плюса» (только нормаль)
out["pitch_sweep"] = []
for nm, d in (("p20_d7p8", 7.8), ("p20_d8_plate_m12", 8.0), ("p20_d8p5", 8.5), ("p20_d9p0", 9.0), ("p20_d10p0", 10.0)):
    o = metrics(nm)
    out["pitch_sweep"].append({"d": d, "D": [round(o["ff"][f]["Dco0"], 2) for f in FR],
                               "sll": [round(beam2d(nm, f)["sll"], 1) for f in FR], "foot": round(o["footprint"][0], 1)})
# одиночные элементы
out["elements"] = []
for key, nm, title in (("orig", "s1_plate_m12", "элемент статьи"), ("E1", "opt_e1_026", "E1 — подстроенный"), ("S", "opt_s1_024", "S — тонкий")):
    o = metrics(nm)
    fx = np.array(next(iter(o["vswr"].values()))["f"])
    v = np.array(next(iter(o["vswr"].values()))["v"])
    sel = (fx >= 32) & (fx <= 35)
    out["elements"].append({"key": key, "title": title, "f": [round(float(x), 3) for x in fx[sel][::4]], "v": [round(float(x), 3) for x in v[sel][::4]],
                            "D": [round(o["ff"][f]["Dco0"], 2) for f in FR if f in o["ff"]], "vmax": round(float(v[(fx >= 33) & (fx <= 35)].max()), 2)})
json.dump(out, open(OUT + r"\data.json", "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("размер", os.path.getsize(OUT + r"\data.json") // 1024, "КБ")
