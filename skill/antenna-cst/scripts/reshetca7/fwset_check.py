# -*- coding: utf-8 -*-
"""Сравнение полноволнового расчёта (fw_*) с расчётом по ДН излучателей в составе решётки -> итог/fw9_check.json"""
import json
import os

import numpy as np

from metrics import TH, PH, metrics, vs_stats
from scan_sweep_lib import beam_at
from scan_study import wide_metrics, PLANES
from strict_lib import sll_strict
from wide_lib import X, cut, width_cut, sll_region, ripple, CUTS

FR = ("33", "34", "35")


def pattern(name, f):
    S = json.load(open(r"work\%s_out\summary.json" % name, encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    return 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * np.sin(th)).sum() * np.radians(1) * np.radians(3)) + 1e-30)


def sll1d(y, t):
    # y over X in [-90,90], main lobe: contiguous >= pk-3 containing t, plus monotonic descent both sides
    m = abs(X) <= 90; x = X[m]; y = y[m]; pk = y.max()
    c = int(np.argmin(abs(x - t)))
    if y[c] < pk - 3: return 0.0
    j = c
    while j > 0 and y[j-1] >= pk-3: j -= 1
    while j > 0 and y[j-1] <= y[j] + 0.1: j -= 1
    k = c
    while k < len(y)-1 and y[k+1] >= pk-3: k += 1
    while k < len(y)-1 and y[k+1] <= y[k] + 0.1: k += 1
    rest = np.r_[y[:j], y[k+1:]]
    return float(rest.max() - pk) if len(rest) else -99

import sys
TAG = sys.argv[1]
plan = json.load(open(r"итог\%s_plan.json" % TAG, encoding="utf-8"))
out = {}
for n, p in plan.items():
    if not os.path.exists(r"work\%s_out\summary.json" % n):
        continue
    vs = vs_stats(metrics(n), 33, 35)[0]
    r = {"plan": p, "vswr": vs}
    if p["kind"] == "narrow":
        ph0 = PLANES[p["plane"]][0]
        r["worst"] = max(beam_at(pattern(n, f)[TH <= 90], p["th0"], ph0)["sll"] for f in FR)
        r["model"] = p["model_worst"]
        msg = "узкий %s %d°: УБЛ CST %.1f, модель %.1f, КСВН %.2f" % (p["plane"], p["th0"], r["worst"], r["model"], vs)
    elif p["kind"] == "wide0":
        W, sll, dip, rip = 1e9, -99, 0, 0
        for f in FR:
            D = pattern(n, f)
            pk = D[TH <= 90].max()
            w = {}
            for nm, ip in CUTS.items():
                w[nm], dd = width_cut(cut(D, ip), pk - 3)
                dip = max(dip, dd)
            W = min(W, min(w.values()))
            sll = max(sll, sll_region(D)[0])
            rip = max(rip, ripple(D, pk, w))
        r.update(W=W, sll=sll, dip=dip, ripple=rip, D0=float(np.mean([pattern(n, f)[0, 0] for f in FR])))
        msg = "широкий по нормали (%s): W CST %.1f° (модель %.1f°), УБЛ %.1f, провал %.1f, пульс. %.1f, КНД %.1f (модель %.1f)" % (
            p["method"], W, p["model_W"], sll, dip, rip, r["D0"], p["model_D0"])
    else:
        ph0, ip = PLANES[p["plane"]]
        ms = [wide_metrics(pattern(n, f), p["th0"], ph0, ip) for f in FR]
        r.update(W=min(m[0] for m in ms), sll=max(m[1] for m in ms), dip=max(m[2] for m in ms), ripple=max(m[3] for m in ms),
                 strict=max(sll_strict(pattern(n, f), p["th0"], ph0) for f in FR),
                 inplane=max(sll1d(cut(pattern(n, f), ip), p["th0"]) for f in FR),
                 point=max(pattern(n, f)[TH <= 90].max() - pattern(n, f)[np.argmin(abs(TH - p["th0"])), np.argmin(abs(PH - ph0))] for f in FR))
        msg = "широкий Θ=%g %s %g°: W CST %.1f° (модель ≥ %.1f°), УБЛ %.1f, строгий %.1f (модель, худшее с сечением, %.1f), в сечении %.1f, спад на θ0 %.1f, провал %.1f, пульс. %.1f" % (
            p["Theta"], p["plane"], p["th0"], r["W"], p["model_W"], r["sll"], r["strict"], p["model_worst"], r["inplane"], r["point"], r["dip"], r["ripple"])
    out[n] = r
    print(n, msg, flush=True)
json.dump(out, open(r"итог\%s_check.json" % TAG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
