# -*- coding: utf-8 -*-
"""Воспроизведение evaluate() из opt_cell.py (копия логики) и таблицы скана; влияние выбросов и затравки подбора цепи.
chk_eval.py mode ...
  mode=rep tag [ns]          -> J как в оптимизаторе (seed=1, nstart=30) + варианты затравок
  mode=tab normal_tag best.json scan_tag ...  -> строка таблицы скана с цепью из best.json, с выбросами и без"""
import os, sys, json, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post, match

AR_LIM = 3.74


def evaluate(tag, ns=2, zlo=30.0, zhi=80.0, nstart=30, seed=1, wa=0.1, wmin=2.0, drop=()):
    o, m = post.analyze(tag)
    f = o["f"]
    net = None
    if ns > 0:
        g_ = o["s11"] if np.abs(o["s11"]).max() >= np.abs(o["s22"]).max() else o["s22"]
        v, xn, per = match.best(f, g_, nsec=ns, zlo=zlo, zhi=zhi, nstart=nstart, seed=seed)
        net = [(float(xn[2 * k]), float(xn[2 * k + 1])) for k in range(ns)]
        o, m = post.analyze(tag, net=net)
    keep = np.ones(len(f), bool)
    for fd in drop:
        keep &= np.abs(f - fd) > 1e-6
    rx = (f >= 10.7) & (f <= 12.7) & keep
    tx = (f >= 14.0) & (f <= 14.5) & keep
    eR, eL = o["eR"], o["eL"]
    vR, vL = post.vs(eR)[rx].max(), post.vs(eL)[tx].max()
    arR, arL = o["AR_R"][rx].max(), o["AR_L"][tx].max()
    out = 0.0
    sel = (f > 10.0) & (f < 15.5)
    for g in (eR, eL):
        ff, gg = f[sel], g[sel]
        for i in range(1, len(ff) - 1):
            if gg[i] < gg[i - 1] and gg[i] <= gg[i + 1] and gg[i] < 0.3:
                out += max(0, 10.7 - ff[i]) + max(0, ff[i] - 14.5)
    J = max(vR, vL) + wa * (max(0, arR - AR_LIM) + max(0, arL - AR_LIM)) + (0.0 if ns > 0 else wmin * out)
    return dict(J=J, vR=vR, vL=vL, arR=arR, arL=arL, out=out, net=net, o=o,
                fR=f[rx][np.argmax(post.vs(eR)[rx])], fL=f[tx][np.argmax(post.vs(eL)[tx])])


mode = sys.argv[1]
if mode == "rep":
    tag = sys.argv[2]
    ns = int(sys.argv[3]) if len(sys.argv) > 3 else 2
    t0 = time.time()
    r = evaluate(tag, ns=ns)
    print("%s: J=%.6f vR=%.6f (на %.3f) vL=%.6f (на %.3f) arR=%.5f arL=%.5f out=%.3f цепь %s  [%.1f с]" % (
        tag, r["J"], r["vR"], r["fR"], r["vL"], r["fL"], r["arR"], r["arL"], r["out"],
        " ".join("%.2f/%.2f" % q for q in (r["net"] or [])), time.time() - t0))
    r2 = evaluate(tag, ns=ns, drop=(11.7, 14.25))
    print("   без отсчётов 11,700 и 14,250: J=%.6f vR=%.6f vL=%.6f" % (r2["J"], r2["vR"], r2["vL"]))
    if ns > 0:
        for seed in (2, 3, 4, 5, 6):
            r3 = evaluate(tag, ns=ns, seed=seed)
            print("   затравка %d: J=%.4f vR=%.4f vL=%.4f цепь %s" % (seed, r3["J"], r3["vR"], r3["vL"],
                  " ".join("%.1f/%.1f" % q for q in r3["net"])))
elif mode == "tab":
    js = json.load(open(sys.argv[3], encoding="utf-8"))
    net = [tuple(x) for x in js.get("net", [])] or None
    print("цепь:", net)
    for tag in [sys.argv[2]] + sys.argv[4:]:
        o, m = post.analyze(tag, net=net)
        o0, _ = post.analyze(tag)
        f = o["f"]
        rx, tx = (f >= 10.7) & (f <= 12.7), (f >= 14.0) & (f <= 14.5)
        kR, kL = post.vs(o["eR"]), post.vs(o["eL"])
        # медианный фильтр по 5 точкам против одиночных выбросов
        def med(x, w=5):
            pad = w // 2
            xp = np.pad(x, pad, mode="edge")
            return np.median(np.lib.stride_tricks.sliding_window_view(xp, w), axis=1)
        kRm, kLm = med(kR), med(kL)
        p = m["params"]
        print("%-14s θ=%2g φ=%3g | K приём %.3f (на %.3f), передача %.3f (на %.3f) | после медианного фильтра: %.3f / %.3f | КЭ %.3f / %.3f | потери %.1f %% | без цепи %.3f / %.3f | sig макс %.2f %% | sR=%+d" % (
            tag, p["theta"], p["phi"], kR[rx].max(), f[rx][kR[rx].argmax()], kL[tx].max(), f[tx][kL[tx].argmax()],
            kRm[rx].max(), kLm[tx].max(), o["KE_R"][rx].min(), o["KE_L"][tx].min(),
            100 * max(o["loss_R"][rx].max(), o["loss_L"][tx].max()), post.vs(o0["eR"])[rx].max(), post.vs(o0["eL"])[tx].max(),
            100 * max(o["sigR"][rx].max(), o["sigL"][tx].max()), o["sR"]))
        # вклад составляющих на худшей частоте передачи
        i = np.where(tx)[0][kL[tx].argmax()]
        print("      худшая частота передачи %.3f: |свой|=%.3f |утечка|=%.3f sig=%.4f e=%.3f; излучено в свою КП %.3f, в кросс %.3f, потери %.3f" % (
            f[i], abs(o["gL"][i]), abs(o["isoL"][i]), o["sigL"][i], o["eL"][i], abs(o["co_L"][i]) ** 2, abs(o["x_L"][i]) ** 2, o["loss_L"][i]))
        i = np.where(rx)[0][kRm[rx].argmax()]
        print("      худшая частота приёма    %.3f: |свой|=%.3f |утечка|=%.3f sig=%.4f e=%.3f; излучено в свою КП %.3f, в кросс %.3f, потери %.3f" % (
            f[i], abs(o["gR"][i]), abs(o["isoR"][i]), o["sigR"][i], o["eR"][i], abs(o["co_R"][i]) ** 2, abs(o["x_R"][i]) ** 2, o["loss_R"][i]))
