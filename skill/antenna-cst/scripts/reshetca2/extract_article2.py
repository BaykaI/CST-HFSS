# -*- coding: utf-8 -*-
"""Данные для статьи, версия 2 (полная матрица, 20.10.2026) -> article\\data2.json.
Обозначения: буква - группа (шаг, излучатель), цифра - расстановка:
  1 крест 20, 2 5×5 без углов, 3 5×5, 4 6×6 без углов, 5 6×6, 6 крест 20 со спадом cos² (как у квадратов).
  A: 8 мм, E1;  C: 8 мм, S;  B: 6,5 мм, S;  C′, B′: то же, стержень 16 мм."""
import json
import os

import numpy as np

from metrics import W, TH, PH, metrics, beam2d, vs_stats

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "article")
LAY = [("1", "p20", "крест 20"), ("2", "g21", "5×5 без углов"), ("3", "g25", "5×5"), ("4", "g32", "6×6 без углов"), ("5", "g36", "6×6"),
       ("6", "p20T", "крест 20, спад cos²")]
GRP = [("A", "d8_E1", 8.0, "E1", "шаг 8 мм, излучатель E1"), ("C", "d8_S", 8.0, "S", "шаг 8 мм, излучатель S"),
       ("B", "d6p5_S", 6.5, "S", "шаг 6,5 мм, излучатель S"), ("C′", "d8_SL16", 8.0, "S16", "шаг 8 мм, S, стержень 16 мм"),
       ("B′", "d6p5_SL16", 6.5, "S16", "шаг 6,5 мм, S, стержень 16 мм")]
CASES = [("bs", ""), ("E20", "_E20"), ("H20", "_H20"), ("D20", "_D20")]
FR = ("33", "34", "35")


def have(n):
    return os.path.exists(os.path.join(W, n + "_out", "summary.json"))


def pattern(name, f):
    S = json.load(open("%s/%s_out/summary.json" % (W, name), encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)


def cut(D, phc):
    ip, io = int(round(phc / 3)) % len(PH), int(round((phc + 180) / 3)) % len(PH)
    y = np.r_[D[::-1, io][:-1], D[:, ip]]
    x = np.r_[-TH[::-1][:-1], TH]
    return [round(float(v), 2) for v in np.maximum(y[abs(x) <= 90], -40)]


out = {"designs": [], "x": list(range(-90, 91)), "groups": [g[:1] + g[2:] for g in GRP], "layouts": [l[0::2] for l in LAY]}
for gk, suf, d, el, gname in GRP:
    for lk, lb, lname in LAY:
        base = "%s_%s" % (lb, suf)
        if not have(base):
            continue
        m0 = metrics(base)
        S = json.load(open("%s/%s_out/summary.json" % (W, base), encoding="utf-8"))
        rec = {"key": gk + lk, "base": base, "group": gk, "lay": lk, "title": lname, "pitch": d, "elem": el, "N": m0["N"],
               "footprint": [round(v, 1) for v in m0["footprint"]], "layout": [p[:3] for p in S["spec"]["layout"]], "cases": {}}
        for cname, cs in CASES:
            n = base + cs
            if not have(n):
                continue
            o = metrics(n) if cs else m0
            c = {"f": {}}
            for f in FR:
                b = beam2d(n, f)
                eff = o["ff"][f]["eff_tot"]
                c["f"][f] = {"D": round(b["Dmax"], 2), "RG": round(b["Dmax"] + 10 * np.log10(eff), 2), "th": b["th"], "ph": b["ph"],
                             "hpbw": b["hpbw"], "sll": round(b["sll"], 1), "sll_at": b["sll_at"], "eff": round(eff, 3)}
                if f == "34" or cname == "H20":
                    c["f"][f]["cut"] = cut(pattern(n, f), {"bs": 0, "E20": 90, "H20": 0, "D20": 45}[cname])
            vw, vm = vs_stats(o, 33, 35)
            c["vswr_max"], c["vswr_med"] = round(vw, 2), round(vm, 2)
            if cname == "bs":
                fx = np.array(next(iter(o["vswr"].values()))["f"])
                sel = (fx >= 32) & (fx <= 35)
                c["vswr_curves"] = {"f": [round(float(v), 3) for v in fx[sel][::4]],
                                    "v": [[round(float(v), 3) for v in np.array(dd["v"])[sel][::4]] for p, dd in sorted(o["vswr"].items())]}
            rec["cases"][cname] = c
        out["designs"].append(rec)
        print(rec["key"], base, list(rec["cases"]))
# исходная A0 (модель статьи после исправлений)
for key, base in (("A0", "p20_d8_tubes_closed_m12"),):
    m0 = metrics(base)
    rec = {"key": key, "base": base, "group": "A0", "lay": "1", "title": "крест 20 (исходная)", "pitch": 8.0, "elem": "A0", "N": m0["N"],
           "footprint": [round(v, 1) for v in m0["footprint"]], "cases": {}}
    for cname, cs in CASES:
        o = metrics(base + cs)
        rec["cases"][cname] = {"f": {f: dict(zip(("D", "sll", "sll_at", "th"), (round(b["Dmax"], 2), round(b["sll"], 1), b["sll_at"], b["th"])))
                                     for f, b in ((f, beam2d(base + cs, f)) for f in FR)}, "vswr_max": round(vs_stats(o, 33, 35)[0], 2)}
        for f in FR:
            rec["cases"][cname]["f"][f]["RG"] = round(rec["cases"][cname]["f"][f]["D"] + 10 * np.log10(o["ff"][f]["eff_tot"]), 2)
        if cname == "H20":
            for f in FR:
                rec["cases"][cname]["f"][f]["cut"] = cut(pattern(base + cs, f), 0)
        if cname == "bs":
            fx = np.array(next(iter(o["vswr"].values()))["f"])
            sel = (fx >= 32) & (fx <= 35)
            rec["cases"][cname]["vswr_curves"] = {"f": [round(float(v), 3) for v in fx[sel][::4]],
                                                  "v": [[round(float(v), 3) for v in np.array(dd["v"])[sel][::4]] for p, dd in sorted(o["vswr"].items())]}
    out["designs"].append(rec)
# одиночные элементы: КСВН и сечения ДН в E (φ 90) и H (φ 0) на 33/34/35 ГГц
out["elements"] = []
for key, nm, title in (("orig", "s1_plate_m12", "исходный"), ("E1", "opt_e1_026", "E1"), ("S", "opt_s1_024", "S"), ("S16", "s1_SL16", "S, 16 мм")):
    if not have(nm):
        continue
    o = metrics(nm)
    fx = np.array(next(iter(o["vswr"].values()))["f"])
    v = np.array(next(iter(o["vswr"].values()))["v"])
    sel = (fx >= 32) & (fx <= 35)
    e = {"key": key, "title": title, "f": [round(float(x), 3) for x in fx[sel][::4]], "v": [round(float(x), 3) for x in v[sel][::4]],
         "D": [round(o["ff"][f]["Dco0"], 2) for f in FR if f in o["ff"]], "vmax": round(float(v[(fx >= 33) & (fx <= 35)].max()), 2), "cuts": {}}
    for f in FR:
        P = pattern(nm, f)
        e["cuts"][f] = {"E": cut(P, 90), "H": cut(P, 0)}
    out["elements"].append(e)
json.dump(out, open(os.path.join(OUT, "data2.json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
print("размер", os.path.getsize(os.path.join(OUT, "data2.json")) // 1024, "КБ;", len(out["designs"]), "решёток")
