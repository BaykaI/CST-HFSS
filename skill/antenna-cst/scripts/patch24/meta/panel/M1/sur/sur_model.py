# -*- coding: utf-8 -*-
"""Суррогат МП-1 целиком: параметры МП -> fu, fv, Qu, Qv, C -> КЭ на оси (двухполюсная модель polan),
импеданс (две моды + R0, X0, Ls, sur_zfit) -> K_стU, D_полн.
  sur_model.py fit [k]        - отбор признаков (до k, LOO) и коэффициенты на обучающем наборе -> sur_model.json
  sur_model.py holdout        - обучение на прогонах до 03:20 (первые 33 в F1), проверка на новых
  sur_model.py show <теги>    - предсказание против CST
Обучающий набор: F1 (квадратная решётка rot 0/90, cscale 0, gm 3-13, невязка двух полюсов < 0,06)."""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from sur_cache import load_all  # noqa: E402
from polan import ke_from_rho  # noqa: E402

K0 = 2 * np.pi * 2.45 / 299.792458
D = load_all()
ZF = {z["tag"]: z for z in json.load(open(os.path.join(HERE, "sur_zfit.json"), encoding="utf-8"))}
B0 = [r for r in D if r["tag"] == "b0"][0]
F0 = {"u": B0["fu"], "v": B0["fv"]}
Q0 = {"u": B0["Qu"], "v": B0["Qv"]}
EXCL = {"c4_dup1", "c4_dup2", "cuts_test_c4"}
OLD = None   # список «старых» тегов для holdout
MJ = os.path.join(HERE, "sur_model.json")


def in_F1(r):
    p = r["p"]
    if p["ms"] != 1 or r["tag"] in EXCL or "fu" not in r:
        return False
    if (p.get("cscale") or 0) > 0 or (p.get("pmy") or 0) not in (0, p["pm"]) or (p.get("amy") or 0) not in (0, p["am"]):
        return False
    if (p.get("rot") or 0) not in (0, 90) or not (3 <= p["gm"] <= 13) or p["pm"] > 17.5:
        return False
    return r.get("res2", 9) < 0.06


def in_T(r):
    """Обучающий набор ансамбля: F1 плюс повёрнутая на 45 решётка (невязка < 0,07)."""
    p = r["p"]
    if in_F1(r):
        return True
    return (p["ms"] == 1 and "fu" in r and (p.get("rot") or 0) == 45 and (p.get("cscale") or 0) == 0
            and 3 <= p["gm"] <= 13 and r.get("res2", 9) < 0.07)


def cand(X, m):
    o = {}
    s2 = np.sin(K0 * X["Hg"]) ** 2
    if m in ("u", "v"):
        f = X[m]
        x = X["u" if m == "v" else "v"]
        o.update(U=f["U"], G=f["G"], B=f["B"], R=f["R"], L=f["L"] / 60.0, GL=f["G"] * f["L"] / 60.0,
                 UL=f["U"] * f["L"] / 60.0, Gt=f["G"] * X["tm"], Ut=f["U"] * X["tm"], Gg=f["G"] * X["gm"] / 10,
                 R2=f["R"] ** 2, Rs=f["R"] * s2, tm=X["tm"], tmL=X["tm"] * f["L"] / 60.0, Bg=f["B"] * X["gm"] / 10,
                 gm=X["gm"] / 10, s2=s2, nr=X["nr"] / 10.0, Gx=x["G"], Ux=x["U"])
    else:
        o.update(Ru=X["u"]["R"], Rv=X["v"]["R"], Gu=X["u"]["G"], Gv=X["v"]["G"], Uu=X["u"]["U"], Uv=X["v"]["U"],
                 B=X["u"]["B"], gm=X["gm"] / 10, tm=X["tm"], s2=s2, span=X["span"] / 60, nr=X["nr"] / 10.0,
                 Sm=X["Sm"] / 60.0, Lu=X["u"]["L"] / 60, Lv=X["v"]["L"] / 60)
    return o


def zpar(r, i):
    z = ZF.get(r["tag"])
    if z is None or z["rms"] > 5:
        return None
    p = z["p"]
    if i == 0:
        return p[0] / r["Qu"]
    if i == 1:
        return p[1] / r["Qv"]
    return p[i]


TARGETS = {
    "fu": (lambda r: (r["fu"] / F0["u"]) ** 2 - 1, "u"),
    "fv": (lambda r: (r["fv"] / F0["v"]) ** 2 - 1, "v"),
    "qu": (lambda r: np.log(r["Qu"] / Q0["u"]), "u"),
    "qv": (lambda r: np.log(r["Qv"] / Q0["v"]), "v"),
    "Ca": (lambda r: r["Ca"], "uv"),
    "Cph": (lambda r: r["Cph"], "uv"),
    "D": (lambda r: r["Dtot"], "uv"),
    "rho_u": (lambda r: zpar(r, 0), "uv"),
    "rho_v": (lambda r: zpar(r, 1), "uv"),
    "R0": (lambda r: zpar(r, 2), "uv"),
    "X0": (lambda r: zpar(r, 3), "uv"),
    "Ls": (lambda r: zpar(r, 4), "uv"),
    "au": (lambda r: zpar(r, 5), "uv"),
    "av": (lambda r: zpar(r, 6), "uv"),
}
KMAX = {"fu": 3, "fv": 3, "qu": 3, "qv": 3, "Ca": 1, "Cph": 2, "D": 2, "rho_u": 1, "rho_v": 2, "R0": 2, "X0": 1,
        "Ls": 2, "au": 1, "av": 2}


def loo(A, y):
    n = len(y)
    e = np.zeros(n)
    for i in range(n):
        m = np.ones(n, bool)
        m[i] = False
        c, *_ = np.linalg.lstsq(A[m], y[m], rcond=None)
        e[i] = A[i] @ c - y[i]
    return e


def rows_xy(name, rows):
    fy, m = TARGETS[name]
    rr = [r for r in rows if fy(r) is not None]
    y = np.array([fy(r) for r in rr])
    C = [cand(r["X"], m) for r in rr]
    return rr, y, C


def select(name, rows, kmax):
    rr, y, C = rows_xy(name, rows)
    keys = list(C[0].keys())
    M = np.array([[c[k] for k in keys] for c in C])
    best = (float(np.std(y)), [])
    for k in range(1, kmax + 1):
        for sub in itertools.combinations(range(len(keys)), k):
            A = np.hstack([M[:, sub], np.ones((len(y), 1))])
            if np.linalg.matrix_rank(A) < A.shape[1]:
                continue
            e = loo(A, y)
            v = float(np.sqrt(np.mean(e ** 2)))
            if v < best[0]:
                best = (v, [keys[j] for j in sub])
    return best


def fit(rows, feats_only=None):
    model = {}
    for name in TARGETS:
        if feats_only and name in feats_only:
            feats = feats_only[name]
            rr, y, C = rows_xy(name, rows)
            A = np.array([[c[k] for k in feats] + [1.0] for c in C])
            v = float(np.sqrt(np.mean(loo(A, y) ** 2)))
        else:
            v, feats = select(name, rows, KMAX[name])
            rr, y, C = rows_xy(name, rows)
            A = np.array([[c[k] for k in feats] + [1.0] for c in C])
        c, *_ = np.linalg.lstsq(A, y, rcond=None)
        res = A @ c - y
        model[name] = dict(feats=feats, coef=[float(x) for x in c], loo=v, sd=float(np.std(res)), n=len(y),
                           xmin={k: float(min(cc[k] for cc in C)) for k in feats},
                           xmax={k: float(max(cc[k] for cc in C)) for k in feats})
    return model


def pv(name, X, model):
    s = model[name]
    x = np.array([cand(X, TARGETS[name][1])[k] for k in s["feats"]] + [1.0])
    return float(x @ np.array(s["coef"]))


FG = np.linspace(2.10, 2.80, 701)
SB = (FG >= 2.40 - 1e-9) & (FG <= 2.50 + 1e-9)


def band_at(x, ok, fc=2.45):
    i0 = int(np.argmin(np.abs(x - fc)))
    if not ok[i0]:
        return None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(x) - 1 and ok[hi + 1]:
        hi += 1
    return (float(x[lo]), float(x[hi]))


def chain(fu, qu, fv, qv, ca, cph, zp):
    """Из параметров мод: КЭ(f), полосы, K(f)."""
    x = FG
    rho = ca * np.exp(1j * np.radians(cph)) * (1 + 1j * qu * (x / fu - fu / x)) / (1 + 1j * qv * (x / fv - fv / x))
    ke = ke_from_rho(rho)
    rhou, rhov, r0, x0, ls, au, av = zp
    z = (r0 + 1j * (x0 + ls * (x - 2.45)) + rhou * qu * np.exp(1j * au) / (1 + 1j * qu * (x / fu - fu / x))
         + rhov * qv * np.exp(1j * av) / (1 + 1j * qv * (x / fv - fv / x)))
    g = np.abs((z - 50) / (z + 50))
    k = (1 + g) / (1 - np.minimum(g, 0.999))
    im = int(np.argmax(np.where((x > 2.2) & (x < 2.75), ke, -9)))
    return dict(E07=band_at(x, ke >= 0.7), E07max=band_at(x, ke >= 0.7, x[im]), KEmax=float(ke[im]), fKEmax=float(x[im]),
                Emin_b=float(ke[SB].min()), K14=band_at(x, k <= 1.4), Kmax_b=float(k[SB].max()), ke=ke, k=k)


def predict(X, model):
    fu = F0["u"] * np.sqrt(max(1 + pv("fu", X, model), 0.05))
    fv = F0["v"] * np.sqrt(max(1 + pv("fv", X, model), 0.05))
    qu = Q0["u"] * np.exp(pv("qu", X, model))
    qv = Q0["v"] * np.exp(pv("qv", X, model))
    ca, cph = pv("Ca", X, model), pv("Cph", X, model)
    zp = [pv(n, X, model) for n in ("rho_u", "rho_v", "R0", "X0", "Ls", "au", "av")]
    o = dict(fu=fu, fv=fv, Qu=qu, Qv=qv, Ca=ca, Cph=cph, D=pv("D", X, model), zp=zp)
    o["cent"] = float(np.sqrt(fu * fv))
    o["Qg"] = float(np.sqrt(qu * qv))
    o["qs"] = o["Qg"] * (fv - fu) / o["cent"]
    o.update(chain(fu, qu, fv, qv, ca, cph, zp))
    # выход признаков за область обучения (доля, макс. по величинам)
    out = 0.0
    for name in ("fu", "fv", "qu", "qv"):
        s = model[name]
        c = cand(X, TARGETS[name][1])
        for k in s["feats"]:
            w = max(s["xmax"][k] - s["xmin"][k], 1e-9)
            out = max(out, (s["xmin"][k] - c[k]) / w, (c[k] - s["xmax"][k]) / w)
    o["extrap"] = float(out)
    return o


def fmtb(b):
    return "-" if not b else "%.3f-%.3f(%3d)" % (b[0], b[1], round(1000 * (b[1] - b[0])))


def compare(rows, model, title):
    print("=" * 30, title)
    print("%-18s | %-38s | %-38s | %-17s %-17s | %-17s %-17s | КЭmin п/д" % (
        "тег", "fu/fv/Qu/Qv предсказ.", "CST", "КЭ>=0,7 пред", "CST", "K<=1,4 пред", "CST"))
    E = {k: [] for k in ("fu", "fv", "Qu", "Qv", "cent", "qs", "Emin", "D")}
    for r in rows:
        o = predict(r["X"], model)
        cent = np.sqrt(r["fu"] * r["fv"])
        qg = np.sqrt(r["Qu"] * r["Qv"])
        qs = qg * (r["fv"] - r["fu"]) / cent
        for k, a, b in (("fu", o["fu"], r["fu"]), ("fv", o["fv"], r["fv"]), ("cent", o["cent"], cent)):
            E[k].append(1000 * (a - b))
        E["Qu"].append(100 * (o["Qu"] / r["Qu"] - 1))
        E["Qv"].append(100 * (o["Qv"] / r["Qv"] - 1))
        E["qs"].append(o["qs"] - qs)
        E["Emin"].append(o["Emin_b"] - r["Emin_b"])
        E["D"].append(o["D"] - r.get("Dtot", np.nan))
        print("%-18s | %.3f %.3f %4.1f %4.1f ц%.3f qs%.2f | %.3f %.3f %4.1f %4.1f ц%.3f qs%.2f | %-17s %-17s | %-17s %-17s | %.2f/%.2f" % (
            r["tag"][:18], o["fu"], o["fv"], o["Qu"], o["Qv"], o["cent"], o["qs"], r["fu"], r["fv"], r["Qu"], r["Qv"], cent, qs,
            fmtb(o["E07max"]), fmtb(r["E07max"]), fmtb(o["K14"]), fmtb(r["K14"]), o["Emin_b"], r["Emin_b"]))
    for k, v in E.items():
        v = np.array(v, float)
        print("   ошибка %-5s СКО %6.3g  среднее %+6.3g  макс %6.3g" % (k, np.sqrt(np.nanmean(v ** 2)), np.nanmean(v),
                                                                     np.nanmax(np.abs(v))))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "fit"
    F1 = [r for r in D if in_F1(r)]
    if cmd == "fit":
        model = fit(F1)
        json.dump(model, open(MJ, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        for n, s in model.items():
            print("%-6s n %2d LOO %.4g  %s  коэф %s" % (n, s["n"], s["loo"], "+".join(s["feats"]),
                                                       " ".join("%.4g" % v for v in s["coef"])))
    elif cmd == "holdout":
        old = set(json.load(open(os.path.join(HERE, "sur_old_tags.json"), encoding="utf-8")))
        tr = [r for r in F1 if r["tag"] in old]
        te = [r for r in F1 if r["tag"] not in old]
        model = fit(tr)
        compare(tr, model, "обучение (%d)" % len(tr))
        compare(te, model, "новые прогоны семейства F1 (%d), в обучении не были" % len(te))
        oth = [r for r in D if r["tag"] not in old and not in_F1(r) and r["p"]["ms"] == 1 and r.get("res2", 9) < 0.06
               and 3 <= r["p"]["gm"] <= 13]
        compare(oth, model, "новые прогоны других семейств (rot 45, cscale), вне обучения")
    elif cmd == "show":
        model = json.load(open(MJ, encoding="utf-8"))
        compare([r for r in D if r["tag"] in sys.argv[2:]], model, "сравнение")
