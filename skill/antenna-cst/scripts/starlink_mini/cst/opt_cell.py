# -*- coding: utf-8 -*-
"""Nelder-Mead ячейки Starlink по CST (FD, нормаль).
Цель J = max(K_стU порта R в 10,7-12,7, K_стU порта L в 14,0-14,5) + wa*max(0, AR-3 дБ в своих полосах)
      + wmin*(суммарный выход минимумов |Г_R|,|Г_L| < 0,3 за пределы 10,7-14,5).
  opt_cell.py TAG start.json|- vars=a,b,c [sc=1 maxfev=80 wa=0.1 wmin=2 fix=json]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\starlink_mini\cst")
import cell  # noqa: E402
import post  # noqa: E402

TAG = sys.argv[1]
P0 = dict(cell.DEFAULT)
if sys.argv[2] != "-":
    js = json.load(open(sys.argv[2], encoding="utf-8"))
    P0.update(js.get("P", js.get("params", js)))
A = dict(a.split("=", 1) for a in sys.argv[3:])
X = A.pop("vars").split(",")
if "fix" in A:
    P0.update(json.loads(A.pop("fix")))
MESHNAME = A.pop("mesh", "fd")          # режим сетки cell.MESH: fd (точный) или fdo (ускоренный для оптимизации)
A = {k: float(v) for k, v in A.items()}
STEPS = dict(t_d=0.15, Ls=0.4, LsB=0.4, yA=0.3, yB=0.3, xA=0.3, lstA=0.3, lstB=0.3, Ws=0.1, b=0.3, wf=0.03,
             D1=0.3, D2=0.3, t_a=0.2, t_rs=0.3, nd2=0.3, rport=0.2, hA=0.4, hB=0.5, s=0.3, rv=0.1, gapc=0.3, xo=0.3, t_r=0.3, eps_r=0.1,
             eps_d=0.3, pkm=0.3, nd1=0.3)
LIM = dict(t_d=(0.2, 1.8), Ls=(3.0, 9.3), LsB=(3.0, 6.5), yA=(-3.5, 0.5), yB=(-0.5, 3.5), xA=(-2.5, 2.5),
           lstA=(0.5, 4.0), lstB=(0.5, 4.0), Ws=(0.25, 0.9), b=(1.0, 3.5), s=(-1.0, 3.0), gapc=(0.3, 2.5), xo=(0.8, 3.5), rv=(4.1, 5.1), t_r=(0.3, 2.5), eps_r=(2.8, 3.2), wf=(0.12, 0.3), D1=(6.0, 9.8),
           D2=(6.0, 9.8), t_a=(0.4, 2.0), t_rs=(1.0, 4.0), nd2=(0.0, 1.5), rport=(3.5, 4.7), hA=(0.0, 3.0),
           hB=(0.0, 3.5), eps_d=(2.0, 4.5), pkm=(0.0, 1.5), nd1=(0.0, 1.5))
LIM["D1"] = (5.0, 9.8)
LIM["D2"] = (5.0, 9.8)
x0 = np.array([P0[k] for k in X])
LOG = cell.ROOT / ("%s.log" % TAG)
BEST = cell.ROOT / "results" / ("%s_best.json" % TAG)
BEST.parent.mkdir(exist_ok=True)
best = [1e9, None]
n = [0]
cache = {}


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a)
    print(s, flush=True)
    with open(LOG, "a", encoding="utf-8") as fh:
        fh.write(s + "\n")


NETS = {}


def evaluate(tag):
    o, m = post.analyze(tag)
    f = o["f"]
    ns = int(A.get("net", 0))
    if ns > 0:
        # идеальная согласующая цепь из ns отрезков на каждой линии, подобранная по активному отражению линии (порт A и B)
        import match
        g_ = o["s11"] if np.abs(o["s11"]).max() >= np.abs(o["s22"]).max() else o["s22"]
        v, xn, per = match.best(f, g_, nsec=ns, zlo=A.get("zlo", 30.0), zhi=A.get("zhi", 80.0), nstart=int(A.get("nstart", 30)))
        net = [(float(xn[2 * k]), float(xn[2 * k + 1])) for k in range(ns)]
        NETS[tag] = net
        o, m = post.analyze(tag, net=net)
    # полное отражение на мост: свой порт + утечка в соседний порт моста (развязка)
    vR, vL, arR, arL = band_metrics(o)
    out = minima_out(o) if ns == 0 else 0.0
    J = max(vR, vL) + A.get("wa", 0.1) * (max(0, arR - 3.74) + max(0, arL - 3.74)) + A.get("wmin", 2.0) * out
    return J, vR, vL, arR, arL, out


EPSF = 1e-6        # допуск на края полос: сетка CST даёт 12,700000000000001 и 14,500000000000002
ARCAP = 15.0       # предел осевого отношения в штрафе, дБ (точка линейной поляризации иначе даёт случайные 40-110 дБ)


def med5(y):
    """Скользящая медиана по 5 точкам: гасит одиночные выбросы данных CST (узлы адаптации 11,7 и 14,25 ГГц, сбои развёртки)."""
    y = np.asarray(y, dtype=float)
    if len(y) < 5:
        return y
    p = np.concatenate(([y[0], y[0]], y, [y[-1], y[-1]]))
    return np.median(np.stack([p[i:i + len(y)] for i in range(5)]), axis=0)


def band_metrics(o):
    """K_стU по полному отражению на входе моста и осевое отношение в своих полосах (приём R, передача L)."""
    f = o["f"]
    rx = (f >= 10.7 - EPSF) & (f <= 12.7 + EPSF)
    tx = (f >= 14.0 - EPSF) & (f <= 14.5 + EPSF)
    kR, kL = med5(post.vs(o["eR"])), med5(post.vs(o["eL"]))
    vR, vL = float(kR[rx].max()), float(kL[tx].max())
    if "AR_R" in o:
        arR = float(np.minimum(med5(o["AR_R"]), ARCAP)[rx].max())
        arL = float(np.minimum(med5(o["AR_L"]), ARCAP)[tx].max())
    else:
        arR = arL = ARCAP
    return vR, vL, arR, arL


def minima_out(o):
    """Суммарный выход минимумов полного отражения (ниже 0,3) за пределы 10,7-14,5 ГГц, ГГц. Учитывается и минимум за краем
    рассчитанного диапазона: если кривая продолжает падать к краю диапазона, штраф равен расстоянию от полосы до края."""
    f = o["f"]
    out = 0.0
    i_lo, i_hi = int(np.argmin(abs(f - 10.7))), int(np.argmin(abs(f - 14.5)))
    for g in (np.abs(o["eR"]), np.abs(o["eL"])):
        g = med5(g)
        for i in range(2, len(f) - 2):
            if g[i] < g[i - 1] and g[i] <= g[i + 1] and g[i] < 0.3:
                out += max(0.0, 10.7 - f[i]) + max(0.0, f[i] - 14.5)
        if f[0] < 10.7 - 0.02 and g[0] < 0.3 and int(np.argmin(g[:i_lo + 1])) == 0:
            out += 10.7 - f[0]
        if f[-1] > 14.5 + 0.02 and g[-1] < 0.3 and int(np.argmin(g[i_hi:])) == len(g[i_hi:]) - 1:
            out += f[-1] - 14.5
    return out


SCAN = {}


def scan_eval(tag, P, J, vmax):
    """Опция scan=θ [sphi=φ sthr=99 starg=2.0 k0lim=1.5 wk0=0]: второй расчёт под углом (с той же цепью, если она есть).
    J_общ = max(J_нормаль, 1,5·K_скан/starg + штраф за эллиптичность под углом) + wk0·max(0, K_нормаль - k0lim).
    Штраф wk0 держит требование по нормали жёстким: оптимизатор улучшает угол, не выходя за k0lim по нормали
    (vmax - чистый K_стU по нормали, без штрафов). sthr: порог, выше которого угол не считается (по умолчанию считается всегда)."""
    if not A.get("scan") or J >= A.get("sthr", 99.0):
        return J
    th, ph = A["scan"], A.get("sphi", 90.0)
    ts = tag + "s"
    mj = cell.ROOT / "runs" / ts / "metrics.json"
    ok = False
    if mj.exists():
        try:
            pp = json.load(open(mj, encoding="utf-8"))["params"]
            ok = abs(float(pp["theta"]) - th) < 1e-6 and abs(float(pp["phi"]) - ph) < 1e-6
        except Exception:
            ok = False
    if not ok:
        Q = dict(P)
        Q.update(theta=th, phi=ph)
        cell.run(DE, Q, ts, mesh=MESHNAME, log=lambda *a: None)
    o, m = post.analyze(ts, net=NETS.get(tag))
    sR, sL, aR, aL = band_metrics(o)
    Js = 1.5 * max(sR, sL) / A.get("starg", 2.0) + A.get("wa", 0.1) * (max(0, aR - 3.74) + max(0, aL - 3.74))
    SCAN[tag] = " | скан K %.2f/%.2f КЭ %.2f/%.2f Jс=%.3f" % (sR, sL, 10 ** (-aR / 20), 10 ** (-aL / 20), Js)
    return max(J, Js) + A.get("wk0", 0.0) * max(0.0, vmax - A.get("k0lim", 1.5))


def cost(x):
    x = np.round(x, 3)
    for i, k in enumerate(X):
        x[i] = min(max(x[i], LIM[k][0]), LIM[k][1])
    key = tuple(x)
    if key in cache:
        return cache[key]
    P = dict(P0)
    P.update({k: float(v) for k, v in zip(X, x)})
    if cell.geometry(P)["clash"]:
        cache[key] = 50.0
        return 50.0
    n[0] += 1
    tag = "%s_%03d" % (TAG, n[0])
    try:
        if key in DONE:
            # повтор после перезапуска: точка уже посчитана в прошлом запуске с тем же TAG
            tag = DONE[key]
            J, vR, vL, arR, arL, out = evaluate(tag)
            J = scan_eval(tag, P, J, max(vR, vL))
            log("  повтор %s x=%s K_R(Rx)=%.2f K_L(Tx)=%.2f КЭ %.2f/%.2f мин %.2f J=%.3f%s" % (
                tag, " ".join("%.3f" % q for q in x), vR, vL, 10 ** (-arR / 20), 10 ** (-arL / 20), out, J, SCAN.get(tag, "")))
            if J < best[0]:
                best[0] = J
                best[1] = dict(tag=tag, P=P, J=J, vR=vR, vL=vL, arR=arR, arL=arL, net=NETS.get(tag), scan=SCAN.get(tag))
                BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
                log("  * лучший", tag, "J %.3f" % J)
            cache[key] = J
            return J
        cell.run(DE, P, tag, mesh=MESHNAME, log=lambda *a: None)
        J, vR, vL, arR, arL, out = evaluate(tag)
        J = scan_eval(tag, P, J, max(vR, vL))
    except Exception as e:
        log("  ошибка", tag, repr(e)[:200])
        cache[key] = 50.0
        return 50.0
    log("  %s x=%s K_R(Rx)=%.2f K_L(Tx)=%.2f КЭ %.2f/%.2f мин %.2f J=%.3f%s" % (
        tag, " ".join("%.3f" % q for q in x), vR, vL, 10 ** (-arR / 20), 10 ** (-arL / 20), out, J,
        ((" цепь " + " ".join("%.0f/%.0f" % q for q in NETS[tag])) if tag in NETS else "") + SCAN.get(tag, "")))
    if J < best[0]:
        best[0] = J
        best[1] = dict(tag=tag, P=P, J=J, vR=vR, vL=vL, arR=arR, arL=arL, net=NETS.get(tag), scan=SCAN.get(tag))
        BEST.write_text(json.dumps(best[1], indent=1, ensure_ascii=False), encoding="utf-8")
        log("  * лучший", tag, "J %.3f" % J)
    cache[key] = J
    return J


DONE = {}
for _m in sorted((cell.ROOT / "runs").glob("%s_[0-9][0-9][0-9]/metrics.json" % TAG)):
    try:
        _p = json.load(open(_m, encoding="utf-8"))["params"]
        _x = np.round(np.array([float(_p[k]) for k in X]), 3)
        DONE[tuple(_x)] = _m.parent.name
        n[0] = max(n[0], int(_m.parent.name.rsplit("_", 1)[1]))
    except Exception:
        pass

if __name__ == "__main__":
    DE = cell.start_de()
    if DONE:
        log("перезапуск: %d посчитанных точек берутся из кэша" % len(DONE))
    log("старт", TAG, dict(zip(X, x0)))
    step = np.array([STEPS.get(k, 0.2) for k in X]) * A.get("sc", 1.0)
    sim = [x0]
    for i in range(len(x0)):
        # шаг с другим знаком, если вершина симплекса упирается в ограничения геометрии
        ok = False
        for sgn_ in (1, -1, 0.5, -0.5, 0.25, -0.25):
            v = x0 + np.eye(len(x0))[i] * step[i] * sgn_
            Q = dict(P0)
            Q.update({k: float(q) for k, q in zip(X, v)})
            if not cell.geometry(Q)["clash"] and all(LIM[k][0] <= q <= LIM[k][1] for k, q in zip(X, v)):
                ok = True
                break
        if not ok:
            log("  ВНИМАНИЕ: вершина %d (%s) упирается в ограничения при любом шаге - старт на границе" % (i + 1, X[i]))
            raise SystemExit(2)
        sim.append(v)
        log("  вершина %d: %s = %.3f" % (i + 1, X[i], v[i]))
    r = minimize(cost, x0, method="Nelder-Mead",
                 options=dict(initial_simplex=np.array(sim), maxfev=int(A.get("maxfev", 80)), xatol=0.01, fatol=0.01))
    log("итог", r.fun, "лучший", best[1]["tag"] if best[1] else None, best[0])
