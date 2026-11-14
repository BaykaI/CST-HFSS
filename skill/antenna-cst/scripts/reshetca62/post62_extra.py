# -*- coding: utf-8 -*-
"""Вспомогательные сводки статьи на излучателях ⌀6,2 (бывшие разовые расчёты): итог/simple_laws.json, phase_models.json,
theory_checks.json, verify_cst.json.  python post62_extra.py [simple|phase|theory|vcst ...]"""
import json
import sys

import numpy as np

import laws
from synth import Array, evaluate, SCANS, FR
from metrics import beam2d

PP = (("pp_g25_d8_S", "C3", 8), ("pp_g36_d8_S", "C5", 8), ("pp_g25_d6p8_S", "B3", 6.8), ("pp_g32_d6p8_S", "B4", 6.8), ("pp_p20_d8_S", "C1", 8))
what = sys.argv[1:] or ["simple", "phase", "theory", "vcst"]


def armlaw(pos, vals):
    m = np.maximum(np.abs(pos[:, 0]), np.abs(pos[:, 1]))
    lv = sorted(set(np.round(m, 3)))
    return np.array([vals[lv.index(round(v, 3))] for v in m])


def spec_amp(A, base):
    sp = json.load(open("specs/%s.json" % base, encoding="utf-8"))
    key = {(round(p[0], 3), round(p[1], 3)): p[2] for p in sp["layout"]}
    return np.array([key[(round(x, 3), round(y, 3))] for x, y in A.pos])


def steer(A, c):
    th0, ph0 = SCANS[c]
    k = 2 * np.pi * 34 / 299.792458
    u0, v0 = np.sin(np.radians(th0)) * np.cos(np.radians(ph0)), np.sin(np.radians(th0)) * np.sin(np.radians(ph0))
    return (-k * (A.pos[:, 0] * u0 + A.pos[:, 1] * v0) + np.pi) % (2 * np.pi) - np.pi


if "simple" in what:
    out = {}
    for pp, lab, d in PP:
        A = Array(pp)
        cand = {"cos² 0,4 (статья)": laws.cosn_ped(A.pos, d, 0.4, 2), "cos² 0,6": laws.cosn_ped(A.pos, d, 0.6, 2),
                "cos² 0,7": laws.cosn_ped(A.pos, d, 0.7, 2), "cos² 0,8": laws.cosn_ped(A.pos, d, 0.8, 2),
                "Гаусс −4 дБ": laws.gauss(A.pos, d, -4), "равномерный": np.ones(A.N)}
        if lab == "C1":
            cand["плечо 1/0,5/0,36"] = armlaw(A.pos, [1, 0.5, 0.36])
            cand["плечо 1/0,6/0,4"] = armlaw(A.pos, [1, 0.6, 0.4])
            cand["плечо 1/0,55/0,5"] = armlaw(A.pos, [1, 0.55, 0.5])
        for k, a in cand.items():
            r = evaluate(A, a)
            out.setdefault(lab, {})[k] = (r["Dbs"], r["worst"], r["vswr"])
            print(lab, "%-22s КНД %.2f худший %.2f КСВН %.2f" % (k, r["Dbs"], r["worst"], r["vswr"]), flush=True)
    json.dump(out, open("итог/simple_laws.json", "w", encoding="utf-8"), ensure_ascii=False)

if "phase" in what:
    out = {}
    for pp, lab, d in PP:
        A = Array(pp)
        amp = spec_amp(A, pp.replace("pp_", ""))
        wc, wk, dD = -99, -99, 0
        for c in ("bs", "E20", "H20", "D20"):
            pw = steer(A, c)
            for f in FR:
                mc = A.metrics(amp * np.exp(1j * pw), f)
                mk = A.metrics(amp * np.exp(1j * pw * float(f) / 34), f)
                wc, wk, dD = max(wc, mc["sll"]), max(wk, mk["sll"]), max(dD, abs(mc["D"] - mk["D"]))
        out[lab] = dict(wc=wc, wk=wk, dD=dD)
        print(lab, "фазы: пост %.2f CST %.2f |ΔКНД| %.2f" % (wc, wk, dD), flush=True)
    json.dump(out, open("итог/phase_models.json", "w", encoding="utf-8"), ensure_ascii=False)

if "theory" in what:
    TH = np.arange(0, 181, 1.0)
    PH = np.arange(0, 360, 3.0)

    def cutH(name, f):
        S = json.load(open("work/%s_out/summary.json" % name, encoding="utf-8"))
        v = [v for k, v in S["ff"].items() if k.split("|")[0] == f][0]
        a = np.loadtxt(v["file"])
        G = 10 * np.log10((a[:, 0] ** 2 + a[:, 2] ** 2).reshape(len(TH), len(PH)))
        return np.r_[-TH[::-1][:-1], TH], np.r_[G[::-1, 60][:-1], G[:, 0]]
    gl = []
    for f in ("33", "34", "35"):
        sg = np.sin(np.radians(20)) - 299.792458 / float(f) / 8.0
        x, y = cutH("pk_S", f)
        est = np.interp(np.degrees(np.arcsin(sg)), x, y) - np.interp(20, x, y)
        b = beam2d("g25_d8_S_H20", f)
        gl.append(dict(f=f, thg=float(np.degrees(np.arcsin(sg))), th_arr=b["sll_at"][0], ph_arr=b["sll_at"][1], sll=b["sll"], est=float(est)))
    eta = {}
    for lab in ("C3", "C5", "B3", "B4"):
        L = json.load(open("итог/laws_%s.json" % lab, encoding="utf-8"))
        uni = next(r for r in L["laws"] if r["name"] == "равномерный")
        err = []
        for r in L["laws"]:
            if r["vswr"] > 1.6 or r["name"].startswith("оптим"):
                continue
            a = np.array(r["amp"])
            err.append(r["Dbs"] - uni["Dbs"] - 10 * np.log10(a.sum() ** 2 / (len(a) * (a ** 2).sum())))
        eta[lab] = dict(mean=float(np.mean(err)), std=float(np.std(err)), n=len(err))
    json.dump(dict(grating=gl, eta=eta), open("итог/theory_checks.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("theory", gl, eta, flush=True)

if "vcst" in what:
    dD, dS = [], []
    for pp, lab, d in PP:
        A = Array(pp)
        base = pp.replace("pp_", "")
        amp = spec_amp(A, base)
        for c, suf in (("bs", ""), ("E20", "_E20"), ("H20", "_H20"), ("D20", "_D20")):
            pw = steer(A, c)
            for f in FR:
                b = beam2d(base + suf, f)
                m = A.metrics(amp * np.exp(1j * pw * float(f) / 34), f)
                dD.append(abs(m["D"] - b["Dmax"]))
                dS.append(abs(m["sll"] - b["sll"]))
    D = json.load(open("article/data2.json", encoding="utf-8"))
    th20 = [d["cases"][c]["f"][f]["th"] for d in D["designs"] for c in ("E20", "H20") if c in d["cases"] for f in FR]
    thD = [d["cases"]["D20"]["f"][f]["th"] for d in D["designs"] if "D20" in d["cases"] for f in FR]
    out = dict(n=len(dD), nD=int((np.array(dD) <= 0.065).sum()), maxD=float(max(dD)), nS=int((np.array(dS) <= 0.5).sum()),
               maxS=float(max(dS)), th20=[min(th20), max(th20)], thD=[min(thD), max(thD)])
    json.dump(out, open("итог/verify_cst.json", "w"), ensure_ascii=False)
    print("vcst", out, flush=True)
