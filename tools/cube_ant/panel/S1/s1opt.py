# -*- coding: utf-8 -*-
"""Оптимизатор ветки S1: суррогат Z(f, p) = Z_b(f) + J(f) (p - p_b) (конечные разности, затем Бройден по каждому
новому расчёту), Нелдер-Мид в доверительной области (|dp_i| <= tr * шаг_i, несколько стартов), расчёты CST пачками
по 2-3 через qopt.json. Состояние s1_state.json (точки, база, якобиан в s1_model.npz), журнал s1_log.json.

Цель: наибольший K_стU в B8 и B3 (с краями) + 0,5 * среднее превышение цели 1,3 + штрафы:
  минимум K_стU вне полосы (окно полоса +-0,2 ГГц) - 2 * отступ / ширина полосы;
  КПД полный (КПД излучательный базы на частотах ДН * (1 - |Г|^2)) ниже 0,80 - 5 * недостача;
  пик R (R > 120 Ом или Q_ширины > 12) ближе 150 МГц к B3 (1,56...1,71 и 1,88...2,03 ГГц) - 1 + R/1000;
  нарушение правил изготовимости (s1gen.rules) - 10 за пункт.
Устойчивая цель (--rob): наибольшее из значений в номинале и в углах допуска (сдвиги параметров DTOL).
  python s1opt.py add тег ...                - добавить посчитанные точки (p из params.x_p)
  python s1opt.py model база тегFD...        - якобиан по конечным разностям от базы
  python s1opt.py show                       - точки, предсказание базы, оптимум суррогата
  python s1opt.py propose тег1 [тег2 [тег3]] [--tr=1.5] [--rob] [--go]
  python s1opt.py update тег ...             - Бройден по новым точкам, база = лучшая точка"""
import copy
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import cubelib as L  # noqa: E402
import s1gen as G  # noqa: E402

D = Path(r"C:\WORK\cube_ant\panel\S1")
ST = D / "s1_state.json"
MODEL = D / "s1_model.npz"
LOG = D / "s1_log.json"
B8, B3 = (0.880, 0.960), (1.710, 1.880)
FGRID = np.round(np.concatenate([np.arange(0.70, 1.16, 0.004), np.arange(1.40, 2.10, 0.004)]), 4)

NAMES = ["p8", "r_d", "r_i", "r_jr", "rp3", "g2"]
STEP = [0.8, 0.6, 0.4, 0.04, 0.8, 0.4]
HFULL = 21.0       # полная высота при сдвиге g2 (g1 = g1_for(HFULL, g2))
FIXED = dict(s_f=0.3, jwin=0.3)
JR = None          # None: кольцо перемычки r_jr по ёмкости cj (estat) при зазоре окна JW 0,3 (островок r1,5 с широким окном
                   # в S1_c1, S1_d1...d3 разрушил B3: большое окно в шляпе меняет моду центра шляпы)
JW = 0.30
# полосы с запасом на сдвиг (устойчивость к допускам): внутри полос цель 1,35, в запасных полосах 1,5
GUARD = dict(B8=(0.871, 0.970), B3=(1.680, 1.910))
WG = 1.35 / 1.5
# углы допуска для устойчивой цели: эквивалентные сдвиги параметров (подтрав 1,5 сигмы кромки = 0,02 мм)
DTOL = [[0, 0, 0, -0.022, 0, 0], [0, 0, 0, 0.022, 0, 0], [0, 0, 0, 0, 0, -0.1], [0, 0, 0, 0, 0, 0.1]]  # C_j +-1,5 % (r_jr +-0,022), g2 +-0,1


CJ_TAB = None


def rjr_tab(cj):
    """r_jr кольца перемычки по cj при зазоре JW (таблица по estat, быстро)."""
    global CJ_TAB
    if CJ_TAB is None:
        rr = np.linspace(0.70, 1.30, 61)
        cs = np.array([G.cj_of(r, JW) for r in rr])
        CJ_TAB = (cs, rr)
    return float(np.interp(cj, CJ_TAB[0], CJ_TAB[1]))


def rjr_exact(cj):
    from scipy.optimize import brentq
    return brentq(lambda r: G.cj_of(r, JW) - cj, 0.5, 1.6, xtol=2e-4)


def geo_kw(p, names=None, fixed=None, exact=False):
    names = names or NAMES
    kw = dict(FIXED if fixed is None else fixed)
    for n, v in zip(names, p):
        if n == "cj":
            kw["jwin"] = JW
            kw["r_jr"] = round(rjr_exact(float(v)), 3) if exact else rjr_tab(float(v))
        else:
            kw[n] = round(float(v), 4)
    if "g2" in kw:
        kw["g1"] = round(G.g1_for(HFULL, kw["g2"]), 4)
    return kw


def make(p, names=None, fixed=None, desc="", **extra):
    names = names or NAMES
    kw = geo_kw(p, names, fixed, exact=True)
    kw.update(extra)
    if not desc:
        desc = "S1 H%.1f: " % G.full_height(dict(G.BASE, **kw)) + ", ".join("%s %.3f" % (n, v) for n, v in zip(names, p))
    kw["desc"] = desc
    P = G.build(**kw)
    P["x_p"] = [float(v) for v in p]
    P["x_names"] = list(names)
    return P, kw


def kv(Z):
    g = np.abs((Z - 50) / (Z + 50))
    return (1 + g) / (1 - np.minimum(g, 0.9999))


def zgrid(tag):
    f, Z, Q, K = L.zq(tag)
    return np.interp(FGRID, f, Z.real) + 1j * np.interp(FGRID, f, Z.imag)


def rad_of(tag):
    """КПД излучательный на сетке FGRID (по частотам ДН, вне - ближайшее)."""
    m = L.load(tag)
    fr = sorted(float(k) for k in m.get("eff", {}))
    if not fr:
        return np.ones_like(FGRID)
    rv = [m["eff"]["%.3f" % x][0] for x in fr]
    out = np.ones_like(FGRID)
    for nm, (a, b) in (("B8", B8), ("B3", B3)):
        ff = [x for x in fr if a - 0.01 <= x <= b + 0.01]
        vv = [m["eff"]["%.3f" % x][0] for x in ff]
        s = (FGRID > a - 0.3) & (FGRID < b + 0.3)
        if ff:
            out[s] = np.interp(FGRID[s], ff, vv)
    return out


def rpk(f, Z, lo=1.40, hi=2.10):
    R = Z.real
    out = []
    for i in range(1, len(f) - 1):
        if lo <= f[i] <= hi and R[i] > R[i - 1] and R[i] >= R[i + 1]:
            h = 0.5 * R[i]
            j = i
            while j > 0 and R[j] > h and f[j] > f[i] - 0.3:
                j -= 1
            k = i
            while k < len(R) - 1 and R[k] > h and f[k] < f[i] + 0.3:
                k += 1
            q = f[i] / max(f[k] - f[j], 1e-6) if (R[j] <= h and R[k] <= h) else 0.0
            out.append((float(f[i]), float(R[i]), float(q)))
    return out


def objective(Z, rad=None, kw=None, target=1.3, detail=False, f=FGRID):
    k = kv(Z)
    s8 = (f >= B8[0] - 1e-9) & (f <= B8[1] + 1e-9)
    s3 = (f >= B3[0] - 1e-9) & (f <= B3[1] + 1e-9)
    k8, k3 = float(k[s8].max()), float(k[s3].max())
    GB = GUARD or dict(B8=(0.871, 0.970), B3=(1.680, 1.910))
    g8 = (f >= GB["B8"][0] - 1e-9) & (f <= GB["B8"][1] + 1e-9)
    g3 = (f >= GB["B3"][0] - 1e-9) & (f <= GB["B3"][1] + 1e-9)
    kg8, kg3 = float(k[g8].max()), float(k[g3].max())
    J = max(k8, k3, WG * kg8, WG * kg3) if GUARD else max(k8, k3)
    pen = {}
    for nm, (a, b), s in (("B8", B8, s8), ("B3", B3, s3)):
        w = (f >= a - 0.2) & (f <= b + 0.2)
        i = int(np.argmin(np.where(w, k, np.inf)))
        if not (a <= f[i] <= b):
            pen["min_" + nm] = 2.0 * min(abs(f[i] - a), abs(f[i] - b)) / (b - a)
    if rad is not None:
        g2 = np.abs((Z - 50) / (Z + 50)) ** 2
        tot = rad * (1 - g2)
        tmin = float(tot[s8 | s3].min())
        if tmin < 0.80:
            pen["eff"] = 5.0 * (0.80 - tmin)
    for fp, R, q in rpk(f, Z):
        if (1.56 <= fp < 1.71 or 1.88 < fp <= 2.03) and (R > 120 or q > 12):
            pen["res_%.3f" % fp] = 1.0 + R / 1000.0
    if kw is not None:
        bad = G.rules(kw)
        if bad:
            pen["rules"] = 10.0 * len(bad)
    soft = float(np.mean(np.maximum(k[s8 | s3] - target, 0)))
    val = J + 0.5 * soft + sum(pen.values())
    if detail:
        return dict(J=float(val), k8=k8, k3=k3, e8=[float(k[s8][0]), float(k[s8][-1])],
                    e3=[float(k[s3][0]), float(k[s3][-1])], kg8=kg8, kg3=kg3, pen=pen)
    return float(val)


def load_state():
    if ST.exists():
        return json.load(open(ST, encoding="utf-8"))
    return dict(names=NAMES, pts=[])


def save_state(s):
    ST.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")


def p_of(tag, names=NAMES):
    m = L.load(tag)
    g = m["params"].get("_geo") or {}
    out = []
    for n in names:
        if n == "cj":
            out.append(round(G.cj_of(float(g["r_jr"]), float(g["jwin"]), float(g.get("dj", 0.8))), 5))
        else:
            out.append(float(g[n]))
    return out


def add(s, tag):
    if any(q["tag"] == tag for q in s["pts"]):
        return
    m = L.load(tag)
    if m is None or "error" in m:
        print(tag, "нет результата")
        return
    p = p_of(tag, s["names"])
    kw = dict(m["params"].get("_geo") or {})
    d = objective(zgrid(tag), rad_of(tag), kw, detail=True)
    s["pts"].append(dict(tag=tag, p=p, J=d["J"], k8=d["k8"], k3=d["k3"], e8=d["e8"], e3=d["e3"], pen=d["pen"],
                         kg8=d["kg8"], kg3=d["kg3"], H=m["params"].get("_H")))


def save_model(base, pb, Zb, Jm, rad):
    np.savez(MODEL, base=base, pb=pb, Zb=Zb, Jm=Jm, rad=rad)


def load_model():
    z = np.load(MODEL, allow_pickle=True)
    return str(z["base"]), z["pb"], z["Zb"], z["Jm"], z["rad"]


def broyden(pb, Zb, Jm, tag, s):
    P = {q["tag"]: q for q in s["pts"]}
    dp = np.array(P[tag]["p"]) - pb
    if float(dp @ dp) < 1e-12:
        return Jm
    r = zgrid(tag) - Zb - Jm @ dp
    return Jm + np.outer(r, dp) / float(dp @ dp)


def kw_of(p, names=NAMES):
    return geo_kw(p, names)


def predict(pb, Zb, Jm, p):
    return Zb + Jm @ (np.asarray(p) - pb)


def robust_val(pb, Zb, Jm, rad, p, rob=False, detail=False):
    p = np.asarray(p, float)
    kw = kw_of(p)
    d0 = objective(predict(pb, Zb, Jm, p), rad, kw, detail=True)
    if not rob or not DTOL:
        return d0 if detail else d0["J"]
    vals = [d0["J"]]
    for dd in DTOL:
        vals.append(objective(predict(pb, Zb, Jm, p + np.asarray(dd)), rad, kw))
    if detail:
        d0 = dict(d0, Jrob=float(max(vals)), corners=[round(v, 3) for v in vals])
        return d0
    return float(max(vals))


def search(pb, Zb, Jm, rad, step, tr=1.5, starts=16, seed=0, rob=False, center=None, seeds=(0, 1, 2, 3)):
    best = None
    for sd in seeds:
        p, d = search1(pb, Zb, Jm, rad, step, tr, starts, sd + 10 * seed, rob, center)
        v = d.get("Jrob", d["J"])
        if best is None or v < best[0]:
            best = (v, p, d)
    return best[1], best[2]


def search1(pb, Zb, Jm, rad, step, tr=1.5, starts=16, seed=0, rob=False, center=None):
    rng = np.random.default_rng(seed)
    step = np.abs(np.array(step))
    c = pb if center is None else np.asarray(center, float)

    def fun(x):
        if np.any(np.abs(x) > tr):
            return 1e3 + float(np.sum(np.maximum(np.abs(x) - tr, 0)))
        return robust_val(pb, Zb, Jm, rad, c + x * step, rob)
    best = None
    for k in range(starts):
        x0 = np.zeros(len(pb)) if k == 0 else rng.uniform(-tr, tr, len(pb))
        r = minimize(fun, x0, method="Nelder-Mead", options=dict(xatol=1e-3, fatol=1e-5, maxiter=4000))
        if best is None or r.fun < best.fun:
            best = r
    p = c + best.x * step
    return p, robust_val(pb, Zb, Jm, rad, p, rob, detail=True)


def log(entry):
    lg = json.load(open(LOG, encoding="utf-8")) if LOG.exists() else []
    lg.append(entry)
    LOG.write_text(json.dumps(lg, ensure_ascii=False, indent=1), encoding="utf-8")


def show_pts(s):
    for q in s["pts"]:
        print("%-8s %s J %.3f  B8 %.2f (%.2f/%.2f) зап %.2f  B3 %.2f (%.2f/%.2f) зап %.2f %s" % (
            q["tag"], np.round(q["p"], 4), q["J"], q["k8"], q["e8"][0], q["e8"][1], q.get("kg8", 0), q["k3"], q["e3"][0],
            q["e3"][1], q.get("kg3", 0), q.get("pen") or ""))


if __name__ == "__main__":
    cmd = sys.argv[1]
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    opts = {a.split("=")[0]: (a.split("=")[1] if "=" in a else True) for a in sys.argv[2:] if a.startswith("--")}
    s = load_state()
    if opts.get("--noguard"):
        GUARD = {}
    if opts.get("--g3"):
        a3_, b3_ = [float(x) for x in str(opts["--g3"]).split(",")]
        GUARD = dict(B8=GUARD.get("B8", (0.871, 0.970)), B3=(a3_, b3_))
    if cmd == "add":
        for t in args:
            add(s, t)
        save_state(s)
        show_pts(s)
    elif cmd == "model":
        base = args[0]
        P = {q["tag"]: q for q in s["pts"]}
        pb = np.array(P[base]["p"])
        Zb = zgrid(base)
        Jm = np.zeros((len(FGRID), len(pb)), dtype=complex)
        cols = {}
        for t in args[1:]:
            dp = np.array(P[t]["p"]) - pb
            i = int(np.argmax(np.abs(dp)))
            if np.sum(np.abs(dp) > 1e-9) == 1:
                cols.setdefault(i, []).append((dp[i], zgrid(t) - Zb))
            else:
                print("  %s: сдвиг по нескольким параметрам, только Бройден" % t)
        for i, lst in cols.items():
            if len(lst) == 1:
                Jm[:, i] = lst[0][1] / lst[0][0]
            else:                                    # центральная разность по двум точкам
                (d1, z1), (d2, z2) = sorted(lst, key=lambda u: u[0])[:2]
                Jm[:, i] = (z2 - z1) / (d2 - d1)
        for t in args[1:]:
            dp = np.array(P[t]["p"]) - pb
            if np.sum(np.abs(dp) > 1e-9) > 1:
                Jm = broyden(pb, Zb, Jm, t, s)
        rad = rad_of(base)
        save_model(base, pb, Zb, Jm, rad)
        s["base"] = base
        save_state(s)
        print("база", base, pb, objective(Zb, rad, kw_of(pb), detail=True))
    elif cmd == "show":
        show_pts(s)
        base, pb, Zb, Jm, rad = load_model()
        print("база", base, np.round(pb, 3), robust_val(pb, Zb, Jm, rad, pb, rob=True, detail=True))
        tr = float(opts.get("--tr", 1.5))
        p, d = search(pb, Zb, Jm, rad, STEP, tr=tr, rob=bool(opts.get("--rob")))
        print("оптимум суррогата", np.round(p, 3), d)
    elif cmd == "propose":
        tr = float(opts.get("--tr", 1.5))
        rob = bool(opts.get("--rob"))
        base, pb, Zb, Jm, rad = load_model()
        props = []
        p1, d1 = search(pb, Zb, Jm, rad, STEP, tr=tr, seed=1, rob=rob)
        props.append((p1, d1))
        if len(args) > 1:
            p2, d2 = search(pb, Zb, Jm, rad, STEP, tr=tr * 0.6, seed=2, rob=rob)
            props.append((p2, d2))
        if len(args) > 2:
            p3 = pb + 0.5 * (p1 - pb)
            props.append((p3, robust_val(pb, Zb, Jm, rad, p3, rob, detail=True)))
        jobs = []
        for tag, (p, d) in zip(args, props):
            p = [round(float(v), 3) for v in p]
            P, kw = make(p)
            print(tag, p, "предсказание", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items()},
                  "правила", G.rules(kw))
            jobs.append([tag, P])
            log(dict(tag=tag, p=p, pred={k: v for k, v in d.items() if k != "pen"}, pen=d.get("pen"), base=base))
        if opts.get("--go"):
            print(L.enqueue("qopt.json", jobs))
    elif cmd == "rebase":
        # отображение пространств: база Z из другого расчёта (fine, кабель, галтели) с теми же p, якобиан прежний
        base, pb, Zb, Jm, rad = load_model()
        nb = args[0]
        pn = np.array(p_of(nb, s["names"]))
        Zn = zgrid(nb)
        save_model(nb, pn, Zn, Jm, rad_of(nb))
        s["base"] = nb
        save_state(s)
        print("новая база", nb, pn, objective(Zn, rad_of(nb), kw_of(pn), detail=True))
    elif cmd == "update":
        base, pb, Zb, Jm, rad = load_model()
        for t in args:
            add(s, t)
        save_state(s)
        for t in args:
            Jm = broyden(pb, Zb, Jm, t, s)
        best = min(s["pts"], key=lambda q: q["J"])
        if best["tag"] != base:
            nb = best["tag"]
            base, pb, Zb, rad = nb, np.array(best["p"]), zgrid(nb), rad_of(nb)
        save_model(base, pb, Zb, Jm, rad)
        s["base"] = base
        save_state(s)
        show_pts(s)
        print("база", base)








