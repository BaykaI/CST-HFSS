# -*- coding: utf-8 -*-
"""Ансамбль суррогата: для каждой величины лучшие NSUB наборов признаков (LOO) x NB бутстреп-подгонок по F1.
  sur_ens.py build            -> sur_ens.json
Предсказание predict_ens(X, ens, M): M совместных членов (случайный набор и бутстреп по каждой величине),
каждый прогоняется через цепочку (моды -> КЭ, полоса K), возвращаются среднее и СКО."""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sur_model as SM  # noqa: E402

EJ = os.path.join(HERE, "sur_ens.json")
NAMES = ("fu", "fv", "qu", "qv", "Ca", "Cph", "D")
KM = dict(fu=3, fv=3, qu=3, qv=3, Ca=1, Cph=2, D=2)
NSUB, NB = 6, 10
KMOD = json.load(open(os.path.join(HERE, "sur_kmodel.json"), encoding="utf-8"))
# привязка к голому патчу: только признаки, исчезающие без МП, без свободного члена; C и D относительно b0
ANCHOR = True
VAN_M = ["U", "G", "B", "R", "GL", "UL", "Gt", "Ut", "Gg", "R2", "Rs", "Bg", "Gx", "Ux"]
VAN_UV = ["Ru", "Rv", "Gu", "Gv", "Uu", "Uv", "B", "BS", "GLu", "GLv"]
B0REF = dict(Ca=SM.B0["Ca"], Cph=SM.B0["Cph"], D=SM.B0["Dtot"])


def cand_a(X, m):
    c = SM.cand(X, m)
    if m == "uv":
        c["BS"] = X["u"]["B"] * X["Sm"] / 60.0
        c["GLu"] = X["u"]["G"] * X["u"]["L"] / 60.0
        c["GLv"] = X["v"]["G"] * X["v"]["L"] / 60.0
    if not ANCHOR:
        return c
    keep = VAN_UV if m == "uv" else VAN_M
    return {k: c[k] for k in keep}


def rows_xy_a(name, rows):
    rr, y, C = SM.rows_xy(name, rows)
    m = SM.TARGETS[name][1]
    C = [cand_a(r["X"], m) for r in rr]
    if ANCHOR and name in B0REF:
        y = y - B0REF[name]
    return rr, y, C


def topsubs(name, rows, kmax, n):
    rr, y, C = rows_xy_a(name, rows)
    keys = list(C[0].keys())
    M = np.array([[c[k] for k in keys] for c in C])
    res = []
    for k in range(1, kmax + 1):
        for sub in itertools.combinations(range(len(keys)), k):
            A = M[:, sub] if ANCHOR else np.hstack([M[:, sub], np.ones((len(y), 1))])
            if np.linalg.matrix_rank(A) < A.shape[1]:
                continue
            res.append((float(np.sqrt(np.mean(SM.loo(A, y) ** 2))), [keys[j] for j in sub]))
    res.sort(key=lambda t: t[0])
    return res[:n]


def build(rows, seed=1):
    rng = np.random.default_rng(seed)
    ens = {}
    for name in NAMES:
        subs = topsubs(name, rows, KM[name], NSUB)
        rr, y, C = rows_xy_a(name, rows)
        mem = []
        for rms, fs in subs:
            A = np.array([[c[k] for k in fs] + ([] if ANCHOR else [1.0]) for c in C])
            rng_i = [np.arange(len(y))] + [rng.integers(0, len(y), len(y)) for _ in range(NB - 1)]
            for idx in rng_i:
                c, *_ = np.linalg.lstsq(A[idx], y[idx], rcond=None)
                mem.append(dict(feats=fs, coef=[float(v) for v in c], loo=rms, icpt=not ANCHOR))
        ens[name] = dict(members=mem, subs=[dict(loo=r, feats=f) for r, f in subs],
                         xmin={k: float(min(c[k] for c in C)) for k in C[0]},
                         xmax={k: float(max(c[k] for c in C)) for k in C[0]})
    return ens


def kpred(fu, qu, fv, qv):
    """Края K_стU<=1,4 и Kmax(2,40-2,50) по регрессиям sur_kmodel.json (нижний край - средний сдвиг)."""
    cent = np.sqrt(fu * fv)
    qg = np.sqrt(qu * qv)
    F = dict(iQu=1 / qu, iQv=1 / qv, qs=qg * (fv - fu) / cent, iQg=1 / qg, d=fv - fu, fu=fu - 2.3, fv=fv - 2.45,
             cent=cent - 2.4)
    ev = lambda s: float(np.array([F[k] for k in s["feats"]] + [1.0]) @ np.array(s["coef"]))
    khi = fv + ev(KMOD["Khi"]) / 1000
    klo = fu + 0.020
    return klo, khi, ev(KMOD["Kmax3"])


def predict_ens(X, ens, M=60, seed=7, keep=False):
    rng = np.random.default_rng(seed)
    cc = {name: cand_a(X, SM.TARGETS[name][1]) for name in NAMES}
    vals = {name: np.array([float(np.array([cc[name][k] for k in m["feats"]] + ([1.0] if m.get("icpt", True) else []))
                                     @ np.array(m["coef"])) + (B0REF.get(name, 0.0) if not m.get("icpt", True) else 0.0)
                            for m in ens[name]["members"]]) for name in NAMES}
    outs = []
    for j in range(M):
        v = {name: vals[name][rng.integers(0, len(vals[name]))] for name in NAMES}
        fu = SM.F0["u"] * np.sqrt(max(1 + v["fu"], 0.05))
        fv = SM.F0["v"] * np.sqrt(max(1 + v["fv"], 0.05))
        qu = SM.Q0["u"] * np.exp(v["qu"])
        qv = SM.Q0["v"] * np.exp(v["qv"])
        x = SM.FG
        rho = v["Ca"] * np.exp(1j * np.radians(v["Cph"])) * (1 + 1j * qu * (x / fu - fu / x)) / (1 + 1j * qv * (x / fv - fv / x))
        ke = SM.ke_from_rho(rho)
        im = int(np.argmax(np.where((x > 2.2) & (x < 2.75), ke, -9)))
        b45 = SM.band_at(x, ke >= 0.7)
        bmx = SM.band_at(x, ke >= 0.7, x[im])
        klo, khi, kmax = kpred(fu, qu, fv, qv)
        cent = np.sqrt(fu * fv)
        qg = np.sqrt(qu * qv)
        outs.append(dict(fu=fu, fv=fv, Qu=qu, Qv=qv, cent=cent, Qg=qg, qs=qg * (fv - fu) / cent, D=v["D"],
                         Emin=float(ke[SM.SB].min()), KEmax=float(ke[im]), fKEmax=float(x[im]),
                         E07lo=bmx[0] if bmx else np.nan, E07hi=bmx[1] if bmx else np.nan,
                         E07w=(bmx[1] - bmx[0]) if bmx else 0.0, E45w=(b45[1] - b45[0]) if b45 else 0.0,
                         Klo=klo, Khi=khi, Kmax=kmax, Cph=v["Cph"], Ca=v["Ca"], ke=ke if keep else None))
    res = {}
    for k in outs[0]:
        if k == "ke":
            continue
        a = np.array([o[k] for o in outs], float)
        res[k] = (float(np.nanmean(a)), float(np.nanstd(a)))
    res["p_E07"] = float(np.mean([o["E07w"] > 0 for o in outs]))
    # выход за область обучения
    out = 0.0
    for name in ("fu", "fv", "qu", "qv"):
        e = ens[name]
        for k in set(f for s in e["subs"] for f in s["feats"]):
            w = max(e["xmax"][k] - e["xmin"][k], 1e-9)
            out = max(out, (e["xmin"][k] - cc[name][k]) / w, (cc[name][k] - e["xmax"][k]) / w)
    res["extrap"] = float(out)
    if keep:
        res["ke_all"] = np.array([o["ke"] for o in outs])
    return res


if __name__ == "__main__":
    F1 = [r for r in SM.D if SM.in_T(r)]
    ens = build(F1)
    json.dump(ens, open(EJ, "w", encoding="utf-8"), ensure_ascii=False)
    for name in NAMES:
        print("%-4s " % name + " | ".join("%.4g %s" % (s["loo"], "+".join(s["feats"])) for s in ens[name]["subs"]))
    # самопроверка на обучающих
    print("\nсамопроверка (ансамбль, обучающие): тег, Emin пред±СКО / CST, центр, qs")
    for r in F1[:50]:
        o = predict_ens(r["X"], ens, M=40)
        cent = np.sqrt(r["fu"] * r["fv"])
        qs = np.sqrt(r["Qu"] * r["Qv"]) * (r["fv"] - r["fu"]) / cent
        print("%-18s Emin %.2f±%.2f / %.2f | центр %.3f±%.3f / %.3f | qs %.2f±%.2f / %.2f | Qg %.1f±%.1f / %.1f" % (
            r["tag"], o["Emin"][0], o["Emin"][1], r["Emin_b"], o["cent"][0], o["cent"][1], cent, o["qs"][0], o["qs"][1], qs,
            o["Qg"][0], o["Qg"][1], np.sqrt(r["Qu"] * r["Qv"])))
