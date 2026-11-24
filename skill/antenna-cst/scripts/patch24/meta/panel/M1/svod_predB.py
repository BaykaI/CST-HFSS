# -*- coding: utf-8 -*-
"""Сводящий: грубая интерполяция семейства одиночной петли вдоль u (Nm 1, rot 45, amy 8, wm 1, tm 0,8) по прогонам CST.
Для каждой частоты f (сетка 2,30-2,70 шаг 5 МГц) КЭ на оси (зонд) и K_стU аппроксимируются по точкам
  y(f) = a + b*x + c*x^2 + d*g,   x = am - 33, g = gm - 25,
затем по кривым считаются КЭmin и Kmax в 2,40-2,50 и полосы КЭ>=0,7 и K<=1,4 вокруг 2,45. Оценка ошибки: исключение по одной.
Только чтение runs. Запуск: svod_predB.py [партия.json]"""
import json
import sys

import numpy as np

R = r"C:\WORK\patch24\meta\runs\%s\%s"
F = np.round(np.arange(2.30, 2.7001, 0.005), 3)
SEL = (F >= 2.40 - 1e-9) & (F <= 2.50 + 1e-9)
TRAIN = ["ms1B_001", "ms2D_001", "B_uL355_g28", "B_uL375_g28", "B_uL365_g32", "B_uL375_g22", "B_uL395_g28"]


def curves(tag):
    d = np.load(R % (tag, "data.npz"))
    g = np.abs(d["s11"])
    k = (1 + g) / (1 - np.minimum(g, 0.999))
    ke = np.interp(F, d["probe_0_0_f"], d["probe_0_0_r"])
    return ke, np.interp(F, d["f"], k)


def params(tag):
    return json.load(open(R % (tag, "metrics.json"), encoding="utf-8"))["params"]


def feat(P):
    x, g = float(P["am"]) - 33.0, float(P["gm"]) - 25.0
    return np.array([1.0, x, x * x, g])


def band(y, ok):
    i0 = int(np.argmin(np.abs(F - 2.45)))
    if not ok[i0]:
        return None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(F) - 1 and ok[hi + 1]:
        hi += 1
    return float(F[lo]), float(F[hi])


def summ(ke, k):
    return dict(KEmin=float(ke[SEL].min()), Kmax=float(k[SEL].max()), E07=band(F, ke >= 0.7), K14=band(F, k <= 1.4),
                KE=[float(np.interp(q, F, ke)) for q in (2.40, 2.45, 2.50)], K=[float(np.interp(q, F, k)) for q in (2.40, 2.45, 2.50)])


def fit(tags):
    X = np.array([feat(params(t)) for t in tags])
    KE = np.array([curves(t)[0] for t in tags])
    KK = np.array([curves(t)[1] for t in tags])
    lam = 1e-3 * np.eye(X.shape[1])
    lam[0, 0] = 0.0
    A = np.linalg.solve(X.T @ X + lam, X.T)
    return A @ KE, A @ KK


def pred(P, ce, ck):
    x = feat(P)
    return summ(x @ ce, x @ ck)


fmt = lambda b: "-" if not b else "%.3f-%.3f(%d)" % (b[0], b[1], round(1000 * (b[1] - b[0])))

if __name__ == "__main__":
    tags = []
    for t in TRAIN:
        try:
            curves(t)
            tags.append(t)
        except Exception:
            pass
    print("обучение:", ", ".join(tags))
    # исключение по одной
    errs = []
    for i, t in enumerate(tags):
        rest = tags[:i] + tags[i + 1:]
        ce, ck = fit(rest)
        p = pred(params(t), ce, ck)
        s = summ(*curves(t))
        errs.append((p["KEmin"] - s["KEmin"], p["Kmax"] - s["Kmax"]))
        print("  LOO %-14s КЭmin %.2f (CST %.2f)  Kmax %.2f (CST %.2f)  КЭ>=0,7 %s (CST %s)" % (
            t, p["KEmin"], s["KEmin"], p["Kmax"], s["Kmax"], fmt(p["E07"]), fmt(s["E07"])))
    e = np.array(errs)
    print("  СКО LOO: КЭmin %.3f, Kmax %.3f" % tuple(np.sqrt((e ** 2).mean(0))))
    ce, ck = fit(tags)
    if len(sys.argv) > 1:
        out = {}
        for tag, P in json.load(open(sys.argv[1], encoding="utf-8")):
            p = pred(P, ce, ck)
            out[tag] = p
            note = ""
            if float(P.get("rot", 45)) != 45 or float(P.get("amy", 8)) != 8 or float(P.get("wm", 1)) != 1 or float(P["am"]) > 40:
                note = "  (вне семейства модели: только базовая точка по am, gm)"
            print("%-17s am %.1f gm %.0f | КЭ 2,40/2,45/2,50 %s | КЭmin %.2f | КЭ>=0,7 %s | K 2,40/2,45/2,50 %s | Kmax %.2f | K<=1,4 %s%s" % (
                tag, P["am"], P["gm"], "/".join("%.2f" % v for v in p["KE"]), p["KEmin"], fmt(p["E07"]),
                "/".join("%.2f" % v for v in p["K"]), p["Kmax"], fmt(p["K14"]), note))
        json.dump(out, open(sys.argv[1].replace(".json", ".pred.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
