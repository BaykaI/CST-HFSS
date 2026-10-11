# -*- coding: utf-8 -*-
"""Глобальный поиск CMA-ES для печатного диполя B8+B3 (sleeve): поколение из lam точек считается одним пакетом
на пуле рабочих (локальные + кластер CST DC). Цель — сглаженный максимум КСВН в B8 + штрафы (B3, КПД, наклон).
Переменные нормированы на масштабы S (начальный шаг sig0 в долях S); недопустимая геометрия — повторная выборка.
Повторный запуск с тем же tag/seed берёт готовые точки из кэша (по совпадению параметров).
  cma_opt.py tag=... base=dip/x.json xs=a,b,... s=sa,sb,... [lam=14] [gens=40] [sig0=0.8] [seed=1]
             [v3=1.40] [e8=0.94] [e3=0.85] [nw=2] [ndc=12]"""
import json
import sys
import time

import numpy as np

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool, s11

A = {k: v for k, v in (a.split("=", 1) for a in sys.argv[1:])}
TAG = A["tag"]; LOG = gl.ROOT / (TAG + ".log")
B = dict(gl.SLEEVE, **json.load(open(A["base"], encoding="utf-8")))
X = A["xs"].split(","); N = len(X)
S = np.array([float(v) for v in A["s"].split(",")]); assert len(S) == N
BND = dict(xf=(40, 80), yn=(4, 29), xn=(2, 25), L3=(8, 50), w3=(0.6, 12), s3=(0.4, 6), wn=(0.3, 4), tn0=(0.2, 6), hp=(1, 8),
           tp=(1.5, 14), g=(0.5, 6), skg=(0.3, 6), sky=(4, 29), Ltr=(1, 60), wtr=(0.3, 6), Ltr2=(1, 60), wtr2=(0.3, 8),
           Ltr3=(0.5, 60), wtr3=(0.3, 10), ehd=(3, 25), ehb=(0.3, 12), ehs=(0.5, 5), ecd=(6, 30), ecb=(8.5, 20), ecs=(0.5, 5))
LO = np.array([BND[k][0] for k in X]); HI = np.array([BND[k][1] for k in X])
LAM = int(A.get("lam", 14)); GENS = int(A.get("gens", 40)); SIG0 = float(A.get("sig0", 0.8)); SEED = int(A.get("seed", 1))
V3, E8, E3 = float(A.get("v3", 1.40)), float(A.get("e8", 0.94)), float(A.get("e3", 0.85))
L50 = B["xf"] + B["g"] + B["tp"] / 2 - sum(B.get(k, 0) for k in ("Ltr", "Ltr2", "Ltr3", "Ltr4", "Ltr5", "Ltr6"))
pool = Pool(int(A.get("nw", 2)), int(A.get("ndc", 12)))
TK8, TK3 = ["0.880", "0.920", "0.960"], ["1.710", "1.795", "1.880"]


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a); print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


def P_of(x):
    P = dict(B, **dict(zip(X, map(float, x))))
    if P.get("Ltr2", 0) > 0:                                # линия следует за переходом: 50-омный отрезок у SMA прежней длины
        P["Ltr2"] = P["xf"] + P["g"] + P["tp"] / 2 - L50 - P["Ltr"] - sum(P.get(k, 0) for k in ("Ltr3", "Ltr4", "Ltr5", "Ltr6"))
    return P


def margins(P):
    x0 = P["xf"] + P["g"]; W2 = P["Wb"] / 2 - P["ec"]
    sk = [P["sky"] - P["yn"] - 0.5, W2 - 1 - P["sky"], P["g"] + P["xn"] - P["skg"] - 0.3, P["skg"] - 0.3] if P.get("skg", 0) > 0 else []
    sk += [x0 + P["tp"] / 2 - sum(P.get(k, 0) for k in ("Ltr", "Ltr2", "Ltr3", "Ltr4", "Ltr5", "Ltr6")) - 5, P.get("Ltr2", 1) - 1]
    if P.get("ehd", 0) > 0:
        xs_ = P["Lb"] - P["ec"] - P["ehd"] - P.get("ehs", 1)
        sk += [xs_ - (x0 + P["L3"] + P["s3"]) - 2, xs_ - (x0 + P["xn"]) - 3, P["ehb"] - 0.3, 2 * W2 - 2 - P["ehb"]]
    if P.get("ecd", 0) > 0:
        xe, segs = x0 + P["tp"] / 2, []
        for kL, kw in (("Ltr", "wtr"), ("Ltr2", "wtr2"), ("Ltr3", "wtr3"), ("Ltr4", "wtr4"), ("Ltr5", "wtr5"), ("Ltr6", "wtr6")):
            if P.get(kL, 0) > 0:
                segs.append((xe - P[kL], xe, P[kw])); xe -= P[kL]
        segs.append((0.0, xe, P["wm"]))
        a1, a2 = P["ecd"] - 2, P["ecd"] + P.get("ecs", 1) + 2
        wl = max([w for x1, x2, w in segs if x2 > a1 and x1 < a2] or [P["wm"]])
        sk += [P["ecb"] - wl - 4, P["ecd"] - 6, P["xf"] - 2 - P["ecd"] - P.get("ecs", 1), 2 * W2 - 2 - P["ecb"]]
    return np.array(sk + [W2 - 0.3 - P["yn"], P["yn"] - P["wn"] - P["w3"] / 2 - P["s3"] - 0.5, P["yn"] - P["hp"] - 1,
                          P["xn"] - P["tn0"] - P["wn"] - 0.3, P["xn"] - 0.2 - P["tp"], P["tp"] - 0.15 - P["tn0"],
                          P["w3"] / 2 + P["s3"] + 2 - P["hp"], P["Lb"] - P["ec"] - 3 - x0 - P["L3"] - P["s3"],
                          P["L3"] + P["s3"] - P["xn"] - 0.5, P["Lb"] - 30 - P["xf"]])


def fitness(t):
    """-> (f, сводка) для посчитанной точки t."""
    f, s = s11(t); g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999))
    b8 = (f >= 0.879) & (f <= 0.961); b3 = (f >= 1.709) & (f <= 1.881)
    gp = (np.mean(g[b8] ** 16)) ** (1 / 16)                 # сглаженный максимум |Г| в B8
    v8s = (1 + gp) / (1 - gp); v8 = v[b8].max(); v3 = v[b3].max()
    m = json.load(open(gl.ROOT / "runs" / t / "metrics.json", encoding="utf-8")); e = m.get("eff", {}); tl = m.get("tilt", {})
    e8 = min(e[k][0] for k in TK8) if all(k in e for k in TK8) else 0.0
    e3 = min(e[k][0] for k in TK3) if all(k in e for k in TK3) else 0.0
    t3 = min(tl.get(k, 0.0) for k in TK3)
    F = v8s + 5 * max(0.0, v3 - V3) + 20 * max(0.0, E8 - e8) + 20 * max(0.0, E3 - e3) + 0.02 * max(0.0, -t3)
    return F, "B8 %.3f B3 %.3f КПДизл B8 %.1f B3 %.1f накл.B3 %+.1f" % (v8, v3, 100 * e8, 100 * e3, t3)


cnt = [0]


def evaluate(xs):
    des, tags, bad = [], [], {}
    for x in xs:
        P = P_of(x); cnt[0] += 1; t = "%s_%04d" % (TAG, cnt[0])
        mg = margins(P).min()
        if mg < 0:                                          # недопустимую геометрию не считать
            tags.append(t); bad[t] = 10.0 - mg; continue
        while True:                                         # кэш по имени — только если та же геометрия
            mj = gl.ROOT / "runs" / t / "metrics.json"
            if not (gl.ROOT / "results" / (t + ".json")).exists():
                break
            if mj.exists() and (gl.ROOT / "runs" / t / "s11.npz").exists():
                old = json.load(open(mj, encoding="utf-8"))["params"]
                if all(abs(float(old.get(k, 0)) - float(P[k])) < 1e-9 for k in X):
                    break
            t += "b"
        des.append((t, P)); tags.append(t)
    res = pool.run(des, timeout=5400) if des else {}
    out = []
    for t in tags:
        if t in bad:
            out.append((bad[t], "недопустимая геометрия")); continue
        if not res[t].get("ok") or not (gl.ROOT / "runs" / t / "s11.npz").exists():
            out.append((10.0, "отказ: " + str(res[t].get("err"))[:80])); continue
        try:
            out.append(fitness(t))
        except Exception as e:
            out.append((10.0, "ошибка разбора " + repr(e)[:60]))
    return out, tags


# ---------------- CMA-ES (Hansen), переменные u: x = x0 + S*u ----------------
rng = np.random.default_rng(SEED)
x0 = np.clip(np.array([float(B[k]) for k in X]), LO, HI)
mu = LAM // 2
w = np.log(mu + 0.5) - np.log(np.arange(1, mu + 1)); w /= w.sum(); mueff = 1 / np.sum(w ** 2)
cs = (mueff + 2) / (N + mueff + 5); ds = 1 + 2 * max(0.0, np.sqrt((mueff - 1) / (N + 1)) - 1) + cs
cc = (4 + mueff / N) / (N + 4 + 2 * mueff / N); c1 = 2 / ((N + 1.3) ** 2 + mueff)
cmu = min(1 - c1, 2 * (mueff - 2 + 1 / mueff) / ((N + 2) ** 2 + mueff))
chiN = np.sqrt(N) * (1 - 1 / (4 * N) + 1 / (21 * N ** 2))
m = np.zeros(N); sig = SIG0; C = np.eye(N); ps = np.zeros(N); pc = np.zeros(N)
r0, t0 = evaluate([x0]); (F0, s0), = r0
best = (F0, x0.copy(), t0[0], s0)
log("старт", best[2], "F=%.4f" % F0, s0)
for gen in range(GENS):
    Dv, Bm = np.linalg.eigh(C); Dv = np.sqrt(np.maximum(Dv, 1e-20))
    U, Y, XS = [], [], []
    for k in range(LAM):
        for _ in range(50):                                 # недопустимая геометрия — новая выборка
            z = rng.standard_normal(N); y = Bm @ (Dv * z); u = m + sig * y
            x = np.clip(x0 + S * u, LO, HI)
            if margins(P_of(x)).min() >= 0:
                break
        U.append(u); Y.append(y); XS.append(x)
    res, tags = evaluate(XS)
    Fs = np.array([r[0] for r in res]) + np.array([0.05 * np.sum(((x0 + S * u) - x) ** 2 / S ** 2) for u, x in zip(U, XS)])
    order = np.argsort(Fs)
    for i in order[:3]:
        log("  %s F=%.4f %s" % (tags[i], Fs[i], res[i][1]))
    if Fs[order[0]] < best[0]:
        best = (Fs[order[0]], XS[order[0]].copy(), tags[order[0]], res[order[0]][1])
        json.dump(P_of(best[1]), open(gl.ROOT / (TAG + "_best.json"), "w", encoding="utf-8"), indent=1)
    yw = np.sum([w[j] * Y[order[j]] for j in range(mu)], axis=0)
    m = m + sig * yw
    Cis = Bm @ np.diag(1 / Dv) @ Bm.T
    ps = (1 - cs) * ps + np.sqrt(cs * (2 - cs) * mueff) * (Cis @ yw)
    hs = np.linalg.norm(ps) / np.sqrt(1 - (1 - cs) ** (2 * (gen + 1))) < (1.4 + 2 / (N + 1)) * chiN
    pc = (1 - cc) * pc + hs * np.sqrt(cc * (2 - cc) * mueff) * yw
    C = (1 - c1 - cmu) * C + c1 * (np.outer(pc, pc) + (1 - hs) * cc * (2 - cc) * C) + \
        cmu * np.sum([w[j] * np.outer(Y[order[j]], Y[order[j]]) for j in range(mu)], axis=0)
    sig *= np.exp((cs / ds) * (np.linalg.norm(ps) / chiN - 1))
    log("пок %d: лучшее в поколении %s F=%.4f | всего лучшее %s F=%.4f %s | sigma %.3f" % (
        gen + 1, tags[order[0]], Fs[order[0]], best[2], best[0], best[3], sig))
    json.dump(dict(gen=gen + 1, m=list(m), sig=sig, C=C.tolist(), ps=list(ps), pc=list(pc), cnt=cnt[0]),
              open(gl.ROOT / (TAG + "_state.json"), "w"))
log("ЛУЧШЕЕ", best[2], "F=%.4f" % best[0], best[3], dict(zip(X, np.round(best[1], 3))))
log("DONE")
