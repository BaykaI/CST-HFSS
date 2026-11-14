# -*- coding: utf-8 -*-
"""Сбор полноволновых результатов проверки (work/v_*_out) -> итог\\verify_results.json:
  "laws": {ключ: {тег: {"Dbs", "worst", "vswr", "cases": {case: {f: {"D","sll"}}}}}} - табл. IV и рис. 8 (теги p00…p09, uni, best, arm;
          p04 и ступенчатый крест берутся из полноволновой матрицы article/data2.json);
  "wide": {ключ: {"w1_amp"…: {"W", "D0", "sll1" (монотонный спад), "sll2" (область −10 дБ), "ripple", "vswr", "cuts34": {...}}}} - табл. V, рис. 9."""
import glob
import json
import os
import re

import numpy as np

from metrics import W, TH, PH, metrics, beam2d, vs_stats
from synth import beam
from wide_lib import width_cut, sll_region, ripple, cut, CUTS, X

HERE = os.path.dirname(os.path.abspath(__file__))
FR = ("33", "34", "35")
CASES = (("bs", ""), ("E20", "_E20"), ("H20", "_H20"), ("D20", "_D20"))
D2 = json.load(open(os.path.join(HERE, "article", "data2.json"), encoding="utf-8"))
des = {d["key"]: d for d in D2["designs"]}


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


def from_design(k):
    d = des[k]
    o = {"cases": {c: {f: {"D": d["cases"][c]["f"][f]["D"], "sll": d["cases"][c]["f"][f]["sll"]} for f in FR} for c in d["cases"]}}
    o["Dbs"] = float(np.mean([d["cases"]["bs"]["f"][f]["D"] for f in FR]))
    o["worst"] = max(d["cases"][c]["f"][f]["sll"] for c in d["cases"] for f in FR)
    o["vswr"] = max(d["cases"][c]["vswr_max"] for c in d["cases"])
    return o


out = {"laws": {}, "wide": {}, "missing": []}
names = sorted({re.sub(r"_(E20|H20|D20)$", "", os.path.basename(p)[:-4]) for p in glob.glob(os.path.join(W, "v_*_out"))})
for n in names:
    m = re.match(r"v_([A-Z]\d)_(.+)$", n)
    if not m or m.group(1)[0] == "A":
        continue
    k, tag = m.group(1), m.group(2)
    if tag.startswith("w") and tag != "wall":
        if not have(n):
            out["missing"].append(n)
            continue
        o = metrics(n)
        rec = {"vswr": round(vs_stats(o, 33, 35)[0], 3), "f": {}}
        Wmin, s1, s2, rip, dip, D0 = 1e9, -99, -99, 0.0, 0.0, []
        for f in FR:
            Dp = pattern(n, f)
            pk = Dp[TH <= 90].max()
            w = {}
            for nm, ip in CUTS.items():
                w[nm], dd = width_cut(cut(Dp, ip), pk - 3)
                dip = max(dip, dd)
            b1 = beam(Dp)["sll"]
            b2, _ = sll_region(Dp)
            rp = ripple(Dp, pk, w)
            rec["f"][f] = {"w": w, "D0": float(Dp[0, 0]), "Dpk": float(pk), "sll1": float(b1), "sll2": float(b2), "ripple": rp}
            Wmin, s1, s2, rip = min(Wmin, min(w.values())), max(s1, b1), max(s2, b2), max(rip, rp)
            D0.append(float(Dp[0, 0]))
            if f == "34":
                rec["cuts34"] = {"x": X.tolist(), "H": (cut(Dp, 0) - pk).round(2).tolist(), "E": (cut(Dp, 30) - pk).round(2).tolist(),
                                 "D": (cut(Dp, 15) - pk).round(2).tolist()}
        rec.update(W=Wmin, sll1=s1, sll2=s2, ripple=rip, dip=dip, D0=float(np.mean(D0)))
        out["wide"].setdefault(k, {})[tag] = rec
        continue
    rec = {"cases": {}}
    ok = True
    for cname, suf in CASES:
        nn = n + suf
        if not have(nn):
            out["missing"].append(nn)
            ok = False
            continue
        o = metrics(nn)
        rec["cases"][cname] = {f: {"D": round(b["Dmax"], 2), "sll": round(b["sll"], 2)} for f, b in ((f, beam2d(nn, f)) for f in FR)}
        rec["cases"][cname]["vswr"] = round(vs_stats(o, 33, 35)[0], 3)
    if not ok:
        continue
    if tag == "uni":                                   # ширина луча по нормали для равномерного возбуждения (табл. V)
        Wm, D0 = 1e9, []
        for f in FR:
            Dp = pattern(n, f)
            pk = Dp[TH <= 90].max()
            Wm = min(Wm, min(width_cut(cut(Dp, ip), pk - 3)[0] for ip in CUTS.values()))
            D0.append(float(Dp[0, 0]))
            if f == "34":
                rec["cuts34"] = {"x": X.tolist(), "H": (cut(Dp, 0) - pk).round(2).tolist(), "E": (cut(Dp, 30) - pk).round(2).tolist()}
        rec["W"], rec["D0"] = Wm, float(np.mean(D0))
    rec["Dbs"] = float(np.mean([rec["cases"]["bs"][f]["D"] for f in FR]))
    rec["worst"] = max(rec["cases"][c][f]["sll"] for c in rec["cases"] for f in FR)
    rec["vswr"] = max(rec["cases"][c]["vswr"] for c in rec["cases"])
    out["laws"].setdefault(k, {})[tag] = rec
# из полноволновой матрицы: p = 0,4 (квадраты и «крест, cos²») и ступенчатый крест
for k in ("C3", "C5", "B3", "B4"):
    out["laws"].setdefault(k, {})["p04"] = from_design(k)
for k, kc in (("C1", "C6"),):
    out["laws"].setdefault(k, {})["p04"] = from_design(kc)
    out["laws"][k]["step"] = from_design(k)
json.dump(out, open(os.path.join(HERE, "итог", "verify_results.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("законы:", {k: sorted(v) for k, v in out["laws"].items()})
print("широкий луч:", {k: sorted(v) for k, v in out["wide"].items()})
print("нет:", out["missing"])
