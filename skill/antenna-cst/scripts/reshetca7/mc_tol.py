# -*- coding: utf-8 -*-
"""Допуски диаграммообразующей схемы (Монте-Карло) по ДН излучателей в составе решётки (synth.Array, покомпонентный расчёт).
Ошибки канала: амплитуда N(0, σA) дБ, фаза N(0, σφ)°, независимые по каналам, одинаковые для всех лучей и частот
(статические ошибки схемы); квантование фазы фазовращателя (b бит); отказ одного излучателя (амплитуда 0).
Для каждой решётки и закона одни и те же реализации ошибок (парное сравнение законов).
УБЛ - вне бассейна главного лепестка номинальной ДН (маска номинала; проверяется сравнением с полной заливкой).
  python mc_tol.py [R]   -> итог/mc_tol.json"""
import json
import os
import sys

import numpy as np

from synth import Array, FR, SCANS, PHr, SIN, DA, TH, beam, steer

HERE = os.path.dirname(os.path.abspath(__file__))
R = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
ARR = {"C3": ("pp_g25_d8_S", "g25_d8_S"), "C5": ("pp_g36_d8_S", "g36_d8_S"), "B3": ("pp_g25_d6p8_S", "g25_d6p8_S"),
       "B4": ("pp_g32_d6p8_S", "g32_d6p8_S"), "C1": ("pp_p20_d8_S", "p20T_d8_S")}
TAGS = ["p04", "p06", "uni", "best2", "dc20", "dc30", "ty25", "bin"]
TAGS_C1 = ["p04", "p02", "arm", "best2", "dc20", "dc35", "uni"]
LEVELS = {"e1": (0.25, 2.5), "e2": (0.5, 5.0), "e3": (1.0, 10.0)}
BITS = (4, 5, 6)
CASES = ("bs", "E20", "H20", "D20")
UP = TH <= 90


def amps(A, spec):
    L = json.load(open(os.path.join(HERE, "specs", spec + ".json"), encoding="utf-8"))["layout"]
    d = {(round(l[0], 2), round(l[1], 2)): l[2] for l in L}
    a = np.array([d[(round(x, 2), round(y, 2))] for x, y in A.pos], float)
    return a / a.max()


def dpat(A, a, f):
    """a: (R, N) комплексные возбуждения -> КНД ко-пол., дБ (R, θ ≤ 90, φ)"""
    Et, Ep = A.E[f]
    Ft = np.tensordot(a, Et, 1)
    Fp = np.tensordot(a, Ep, 1)
    Eco = Ft * np.sin(PHr) + Fp * np.cos(PHr)
    U = abs(Ft) ** 2 + abs(Fp) ** 2
    P = (U * SIN).sum(axis=(1, 2)) * DA
    return 10 * np.log10(4 * np.pi * abs(Eco[:, UP]) ** 2 / P[:, None, None] + 1e-30)


def mask_of(D):
    """бассейн главного лепестка номинальной ДН (как synth.beam)"""
    b = beam(np.concatenate([D, np.full((len(TH) - UP.sum(), D.shape[1]), -99.0)]))
    pk = D.max()
    from collections import deque
    it, ip = np.unravel_index(np.argmax(D), D.shape)
    seen = np.zeros_like(D, bool)
    seen[it, ip] = True
    q = deque([(it, ip)])
    nt, npp = D.shape
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a_, b_ = i + di, (j + dj) % npp
            if a_ < 0:
                a_, b_ = 0, (j + npp // 2) % npp
            if a_ >= nt or seen[a_, b_]:
                continue
            if D[a_, b_] <= D[i, j] + 0.05:
                seen[a_, b_] = True
                q.append((a_, b_))
    if it == 0:
        seen[0, :] = True
    assert abs((np.where(seen, -99, D).max() - pk) - b["sll"]) < 1e-6
    return seen


def run(A, a0, errs, masks=None, chunk=250):
    """a0 (N,) вещественные амплитуды; errs (R, N) комплексные множители ошибок (или функция case -> (R, N));
    -> Dbs (R,), worst (R,), vswr (R,), masks"""
    Rr = errs.shape[0] if not callable(errs) else errs("bs").shape[0]
    Dbs = np.zeros(Rr)
    worst = np.full(Rr, -99.0)
    vs = np.zeros(Rr)
    new = masks is None
    masks = masks or {}
    for c in CASES:
        an = steer(A.pos, a0, *SCANS[c])
        e = errs(c) if callable(errs) else errs
        for f in FR:
            if new:
                masks[(c, f)] = mask_of(dpat(A, an[None], f)[0])
            m = masks[(c, f)]
            for s in range(0, Rr, chunk):
                D = dpat(A, an[None] * e[s:s + chunk], f)
                pk = D.reshape(len(D), -1).max(1)
                sl = np.where(m[None], -99, D).reshape(len(D), -1).max(1) - pk
                worst[s:s + chunk] = np.maximum(worst[s:s + chunk], sl)
                if c == "bs":
                    Dbs[s:s + chunk] += pk / len(FR)
        a = an[None] * e
        g = np.abs(np.einsum("fij,rj->rfi", A.S, a) / np.where(abs(a) < 1e-9, 1e-9, a)[:, None, :])
        ok = abs(a) > 1e-9                                     # отказавший излучатель не учитывается
        g = np.where(ok[:, None, :], g, 0)
        vs = np.maximum(vs, ((1 + g) / (1 - np.minimum(g, 0.999))).max(axis=(1, 2)))
    return Dbs, worst, vs, masks


def stats(x):
    return {"mean": float(np.mean(x)), "std": float(np.std(x)), "p10": float(np.percentile(x, 10)),
            "p50": float(np.median(x)), "p90": float(np.percentile(x, 90)), "max": float(np.max(x))}


def quant(c, bits, pos, f0=34.0):
    """множитель ошибки квантования фазы для луча c (фаза отклонения округляется до шага 360/2^b)"""
    th0, ph0 = SCANS[c]
    k = 2 * np.pi * f0 / 299.792458
    u0, v0 = np.sin(np.radians(th0)) * np.cos(np.radians(ph0)), np.sin(np.radians(th0)) * np.sin(np.radians(ph0))
    ph = -k * (pos[:, 0] * u0 + pos[:, 1] * v0)
    st = 2 * np.pi / 2 ** bits
    return np.exp(1j * (np.round(ph / st) * st - ph))[None]


out = json.load(open(os.path.join(HERE, "итог", "mc_tol.json"), encoding="utf-8")) if os.path.exists(
    os.path.join(HERE, "итог", "mc_tol.json")) else {}
for k, (pp, base) in ARR.items():
    A = Array(pp)
    N = A.N
    rng = np.random.default_rng(12345)
    G = {lv: rng.standard_normal((R, N)) for lv in LEVELS}
    P = {lv: rng.standard_normal((R, N)) for lv in LEVELS}
    res = {}
    for tag in (TAGS_C1 if k == "C1" else TAGS):
        spec = base if tag == "p04" else "v_%s_%s" % (k, tag)
        a0 = amps(A, spec)
        Dn, wn, vn, M = run(A, a0, np.ones((1, N), complex))
        r = {"nom": {"Dbs": float(Dn[0]), "worst": float(wn[0]), "vswr": float(vn[0])}, "amin": float(a0.min())}
        for lv, (sa, sp) in LEVELS.items():
            e = 10 ** (sa * G[lv] / 20) * np.exp(1j * np.radians(sp * P[lv]))
            Db, w, v, _ = run(A, a0, e, M)
            r[lv] = {"Dbs": stats(Db), "worst": stats(w), "vswr": stats(v), "_w": w.round(3).tolist(), "_D": Db.round(3).tolist()}
        for b in BITS:
            Db, w, v, _ = run(A, a0, lambda c, b=b: quant(c, b, A.pos), M)
            r["q%d" % b] = {"Dbs": float(Db[0]), "worst": float(w[0]), "vswr": float(v[0])}
        ef = np.ones((N, N), complex)
        np.fill_diagonal(ef, 0)
        Db, w, v, _ = run(A, a0, ef, M)
        r["fail"] = {"Dbs": stats(Db), "worst": stats(w), "worst_at": A.pos[int(np.argmax(w))].tolist()}
        res[tag] = r
        print(k, tag, "ном %.2f/%.2f" % (Dn[0], wn[0]),
              " ".join("%s %.2f±%.2f/%.2f(p90 %.2f)" % (lv, r[lv]["Dbs"]["mean"], r[lv]["Dbs"]["std"], r[lv]["worst"]["mean"],
                                                        r[lv]["worst"]["p90"]) for lv in LEVELS), flush=True)
    out[k] = res
    json.dump(out, open(os.path.join(HERE, "итог", "mc_tol.json"), "w", encoding="utf-8"), ensure_ascii=False)
print("готово")
