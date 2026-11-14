# -*- coding: utf-8 -*-
"""Сбор полноволновых расчётов раздела «Практические ограничения»:
  итог/scan_fw.json  {ключ: {плоскость: {θ0: худший УБЛ по 33–35 ГГц}}} - проверка сканирования 30°/40° (+ 0° и 20° из матрицы)
  итог/tol_fw.json   {вариант: {"Dbs", "worst", "vswr", "eff_rad", "RG", "s1_vswr", "s1_D"}} - допуски изготовления
  итог/mc_fw.json    {ключ_закон: {"worst", "Dbs", "vswr", "emb_worst"}} - реализация ошибок Монте-Карло"""
import json
import os

import numpy as np

from metrics import W, TH, PH, metrics, beam2d, vs_stats

HERE = os.path.dirname(os.path.abspath(__file__))
IT = os.path.join(HERE, "итог")
FR = ("33", "34", "35")


def have(n):
    return os.path.exists(os.path.join(W, n + "_out", "summary.json"))


def dco(name, f):
    S = json.load(open("%s/%s_out/summary.json" % (W, name), encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    D = 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)
    return D[TH <= 90]


from scan_sweep_lib import beam_at  # noqa: E402

# ---- сканирование
scan = {}
for k, b in (("C3", "g25_d8_S"), ("D3", "g25_d7_S"), ("B3", "g25_d6p8_S")):
    r = {}
    for pl, ph0, tag in (("E", 90.0, "E"), ("H", 0.0, "H"), ("D", 45.0, "Dp")):
        r[pl] = {}
        for th in (30, 40):
            n = "%s_%s%d" % (b, tag, th)
            if have(n):
                r[pl][str(th)] = max(beam_at(dco(n, f), th, ph0)["sll"] for f in FR)
        if have(b):
            r[pl]["0"] = max(beam_at(dco(b, f), 0, 0)["sll"] for f in FR)
        if pl != "D" and have("%s_%s20" % (b, tag)):
            r[pl]["20"] = max(beam_at(dco("%s_%s20" % (b, tag), f), 20, ph0)["sll"] for f in FR)
    scan[k] = r
    print(k, r)
json.dump(scan, open(os.path.join(IT, "scan_fw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


# ---- допуски изготовления
def arr_rec(b):
    cs = [b] + [b + s for s in ("_E20", "_H20", "_D20")]
    if not all(have(c) for c in cs):
        return None
    o = metrics(b)
    rec = {"Dbs": float(np.mean([beam2d(b, f)["Dmax"] for f in FR])),
           "worst": max(beam2d(c, f)["sll"] for c in cs for f in FR),
           "vswr": max(vs_stats(metrics(c), 33, 35)[0] for c in cs),
           "eff_rad": float(np.mean([o["ff"][f]["eff_rad"] for f in o["ff"] if f in FR])),
           "RG": float(np.mean([o["ff"][f]["RGco0"] for f in o["ff"] if f in FR]))}
    return rec


tol = {}
for tag in ("", "_eps23", "_eps25", "_eps26", "_eps27", "_Lp1", "_Lm1", "_dp01", "_dm01", "_hp005", "_tan002", "_tan01", "_tan02"):
    b = "g25_d8_S" + tag
    rec = arr_rec(b) or {}
    if have(b) and not rec:
        o = metrics(b)
        rec = {"Dbs": float(np.mean([beam2d(b, f)["Dmax"] for f in FR])), "vswr_bs": vs_stats(o, 33, 35)[0],
               "eff_rad": float(np.mean([o["ff"][f]["eff_rad"] for f in o["ff"] if f in FR])),
               "RG": float(np.mean([o["ff"][f]["RGco0"] for f in o["ff"] if f in FR]))}
    s = "opt_s1_024" + tag
    if have(s):
        o = metrics(s)
        rec["s1_vswr"] = vs_stats(o, 33, 35)[0]
        rec["s1_D"] = float(np.mean([o["ff"][f]["Dco0"] for f in o["ff"] if f in FR]))
    tol[tag or "nom"] = rec
    print(tag or "nom", {k: round(v, 3) for k, v in rec.items()})
json.dump(tol, open(os.path.join(IT, "tol_fw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)

# ---- Монте-Карло: полноволновая реализация против расчёта по ДН
MC = json.load(open(os.path.join(IT, "mc_tol.json"), encoding="utf-8"))
sel = json.load(open(os.path.join(IT, "mc_sel.json")))
mc = {}
for k, tags in (("C3", ("p04", "best2")), ("C1", ("best2", "arm"))):
    for tg in tags:
        cs = ["mc_%s_%s_%s" % (k, tg, c) for c in ("bs", "E20", "H20", "D20")]
        if not all(have(c) for c in cs):
            continue
        i = sel[k]
        mc["%s_%s" % (k, tg)] = {"worst": max(beam2d(c, f)["sll"] for c in cs for f in FR),
                                "Dbs": float(np.mean([beam2d(cs[0], f)["Dmax"] for f in FR])),
                                "vswr": max(vs_stats(metrics(c), 33, 35)[0] for c in cs),
                                "emb_worst": MC[k][tg]["e2"]["_w"][i], "emb_D": MC[k][tg]["e2"]["_D"][i]}
        print(k, tg, mc["%s_%s" % (k, tg)])
json.dump(mc, open(os.path.join(IT, "mc_fw.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
