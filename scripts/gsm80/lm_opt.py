# -*- coding: utf-8 -*-
"""Левенберг–Марквардт по гладкой цели: r = |Г(f)| на сетке частот внутри B8 и B3 (шаг 10 МГц), J = sum r².
Якобиан — конечными разностями одним пакетом на пул рабочих, дальше обновление Бройдена; полный пересчёт раз в NJ итераций.
Кандидаты шага (3 значения lam) считаются параллельно.
  lm_opt.py tag=... base=dip/xxx.json xs=Wb,L9f,... [h=1,2,...] [it=12] [nw=2] [k=v ...]"""
import json
import sys
import time

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, r"C:\WORK\gsm80")
import diplib as gl
from pool import Pool, s11

A = {k: v for k, v in (a.split("=", 1) for a in sys.argv[1:])}
TAG = A.get("tag", "lm"); LOG = gl.ROOT / (TAG + ".log")
B = dict(json.load(open(A["base"], encoding="utf-8")))
X = A["xs"].split(",")
for k, v in A.items():
    if k in B or k in X:
        B[k] = float(v)
H = np.array([float(v) for v in A["h"].split(",")]) if "h" in A else np.ones(len(X))
BND = dict(x_t=(20, 70), d_t=(8, 45), m_a=(4, 58), L9f=(1.5, 95), Lge=(25, 80), xb3=(15, 45), wb3=(1.5, 10), w9=(1, 30),
           wf=(0.6, 10), we=(0.5, 6), Wb=(15, 60), Wc=(12, 40), w_c=(0.2, 1.6), iy1=(1.0, 2.4), Lgh=(0.5, 25), Lgb=(0, 95), wgb=(0.5, 8), x9=(30, 90), wl2=(0.3, 4), m_w=(0.3, 1.5), nl=(5, 15), xv=(12, 40), b3L=(4, 29), b3w=(0.5, 6), b3h=(0, 40),
           # рукавный диполь
           Lb=(100, 130), xf=(40, 80), yn=(4, 29), xn=(2, 25), L3=(8, 50), w3=(0.6, 12), s3=(0.5, 6), wn=(0.3, 4), tn0=(0.2, 6),
           hp=(1, 8), tp=(1.5, 14), Lsl=(0.5, 70), ws=(0.5, 8), wcen=(4, 20), g=(0.5, 6), skg=(0.3, 6), sky=(4, 29), Ltr=(1, 60), wtr=(0.3, 6), Ltr2=(1, 60), wtr2=(0.3, 6), Ltr3=(1, 60), wtr3=(0.3, 6), Ltr4=(0.5, 60), wtr4=(0.3, 10), Ltr5=(0.5, 60), wtr5=(0.3, 10), Ltr6=(0.5, 60), wtr6=(0.3, 10), ehd=(3, 25), ehb=(0.5, 12), ecd=(6, 30), ecb=(8.5, 20),
           Lsn=(0.5, 45), wsn=(0.2, 3), stx=(6, 45), stw=(0.25, 3), sbl=(3, 18.5), sbx=(0.5, 30), shw=(0.3, 8), pbL=(5, 55), pbw=(0.5, 8), pby=(2, 19), pbs=(0, 10))
LO = np.array([BND[k][0] for k in X]); HI = np.array([BND[k][1] for k in X])
LFIX = int(A.get("lfix", 0))                                 # 1 - длина 50-омного отрезка у SMA постоянна (Ltr2 подстраивается)
L50 = B["xf"] + B["g"] + B["tp"] / 2 - sum(B.get(k, 0) for k in ("Ltr", "Ltr2", "Ltr3", "Ltr4", "Ltr5", "Ltr6")) if B.get("sleeve", 0) > 0 else 0.0
FB = np.r_[np.arange(0.880, 0.9601, 0.010), np.arange(1.710, 1.8801, 0.010)]
NET = A["net"].split(",") if "net" in A else None           # согласующая цепь (match.py), номиналы подбираются на каждой точке
if NET:
    import match as MT
    from scipy.optimize import minimize as _min
    FB = np.r_[np.arange(0.880, 0.9601, 0.005), np.arange(1.710, 1.8801, 0.005)]
    NETV = [None]
    PW = float(A.get("pw", 3))
TRAP = float(A.get("trap", 0)) > 0                          # net= — цепь на входе; пробка L||C — первые 2 номинала
NETX = NET
pool = Pool(int(A.get("nw", 2)), int(A.get("ndc", 0))); cnt = [0]


def log(*a):
    s = time.strftime("%H:%M:%S ") + " ".join(str(v) for v in a); print(s, flush=True)
    open(LOG, "a", encoding="utf-8").write(s + "\n")


def P_of(x):
    P = dict(B, **dict(zip(X, map(float, x))))
    if P.get("sleeve", 0) > 0:
        if LFIX and P.get("Ltr2", 0) > 0:                   # линия следует за переходом: отрезок 50 Ом у SMA прежней длины
            P["Ltr2"] = P["xf"] + P["g"] + P["tp"] / 2 - L50 - P["Ltr"] - sum(P.get(k, 0) for k in ("Ltr3", "Ltr4", "Ltr5", "Ltr6"))
        return P
    if "Wgh" in P:
        P["Wgh"] = min(P["Wgh"], P["Wb"])                  # земля у разъёма не шире платы
    P["Wc"] = min(P.get("Wc", P["Wb"]), P["Wb"])
    Wc = P["Wc"]
    lim = 2 * (Wc / 2 - P["we"] - 0.8 if P["x_t"] < P["Lge"] else P["Wb"] / 2 - P["wf"] - 1)
    P["m_a"] = min(P["m_a"], lim)                          # размах меандра прижимается к допустимому, а не бракует шаг
    return P


GAPN = float(A.get("gapn", 0.3))                            # мин. зазор шейка–пластина, мм


def margins(P):
    """Запасы ограничений рукавного диполя (все >= 0 — геометрия допустима); линейны по параметрам."""
    x0 = P["xf"] + P["g"]; W2 = P["Wb"] / 2 - P["ec"]
    sk = [P["sky"] - P["yn"] - 0.5, W2 - 1 - P["sky"], P["g"] + P["xn"] - P["skg"] - 0.3, P["skg"] - 0.3] if P.get("skg", 0) > 0 else []
    if P.get("Ltr", 0) > 0:                                 # участки линии кончаются за площадками SMA (x >= 5)
        sk += [x0 + P["tp"] / 2 - sum(P.get(k, 0) for k in ("Ltr", "Ltr2", "Ltr3", "Ltr4", "Ltr5", "Ltr6")) - 5]
    if P.get("ehd", 0) > 0:                                 # прорези горячего плеча — за вырезом полоски B3 и за юбками
        xs_ = P["Lb"] - P["ec"] - P["ehd"] - P.get("ehs", 1)
        sk += [xs_ - (x0 + P["L3"] + P["s3"]) - 2, xs_ - (x0 + P["xn"]) - 3, P["ehb"] - 0.5, 2 * W2 - 2 - P["ehb"]]
    if P.get("ecd", 0) > 0:                                 # прорези холодного плеча — мостик шире линии питания, вне SMA и зазора
        xe, segs = x0 + P["tp"] / 2, []                     # участки линии (x1, x2, w) — от перехода к SMA
        for kL, kw in (("Ltr", "wtr"), ("Ltr2", "wtr2"), ("Ltr3", "wtr3"), ("Ltr4", "wtr4"), ("Ltr5", "wtr5"), ("Ltr6", "wtr6")):
            if P.get(kL, 0) > 0:
                segs.append((xe - P[kL], xe, P[kw])); xe -= P[kL]
        segs.append((0.0, xe, P["wm"]))
        a1, a2 = P["ecd"] - 2, P["ecd"] + P.get("ecs", 1) + 2   # под мостиком — только участки, перекрывающие прорези
        wl = max([w for x1, x2, w in segs if x2 > a1 and x1 < a2] or [P["wm"]])
        sk += [P["ecb"] - wl - 4, P["ecd"] - 6, P["xf"] - 2 - P["ecd"] - P.get("ecs", 1), 2 * W2 - 2 - P["ecb"]]
    if P.get("sbl", 0) > 0:                                 # шлейф: над землёй холодного плеча, мимо прорезей ecd, внутри платы
        sk += [P["xf"] - 1.5 - P["stx"] - P["stw"] / 2, P["stx"] - P["stw"] / 2 - 6, W2 - 1.2 - P["sbl"],
               P["sbl"] - 3, P["stw"] - 0.25,
               (abs(P["stx"] - P["ecd"] - P.get("ecs", 1) / 2) - P.get("ecs", 1) / 2 - P["stw"] / 2 - 1.5) if P.get("ecd", 0) > 0 else 1.0]
        if P.get("sbx", 0) > 0:                             # второе колено: внутри платы и правее прорезей ecd
            sk += [P["stx"] - P["sbx"] - P["stw"] / 2 - 6,
                   (P["stx"] - P["sbx"] - P["stw"] / 2 - (P["ecd"] + P.get("ecs", 1)) - 1.5) if P.get("ecd", 0) > 0 else 1.0]
    if P.get("Lsn", 0) > 0:                                 # ступенчатая щель: внутри щели и короче щели
        sk += [P["Lsl"] - 1 - P["Lsn"], P["ws"] - 0.1 - P["wsn"], P["wsn"] - 0.2]
    if P.get("shw", 0) > 0:                                 # замыкающие полоски не шире края над юбкой/пластиной
        sk += [W2 - 1 - P["shw"], W2 - P["shw"] - P["yn"] - 1, W2 - P["shw"] - P["hp"] - 1]
    if P.get("pbL", 0) > 0:                                 # нижние полоски: внутри платы, мимо микрополоски и площадок SMA
        wl0 = max([P["wm"]] + [P.get(kw, P["wm"]) for kL, kw in (("Ltr", "wtr"), ("Ltr2", "wtr2"), ("Ltr3", "wtr3"), ("Ltr4", "wtr4"), ("Ltr5", "wtr5"), ("Ltr6", "wtr6")) if P.get(kL, 0) > 0])
        sk += [P["Lb"] - P["ec"] - 1 - (P["xf"] - P["pbs"] + P["pbL"]), W2 - P["pby"] - P["pbw"] / 2,
               P["pby"] - P["pbw"] / 2 - wl0 / 2 - 0.6, P["pbL"] - P["pbs"] - 3, P["xf"] - P["pbs"] - 6]
    return np.array(sk + [W2 - 0.3 - P["yn"], P["yn"] - P["wn"] - P["w3"] / 2 - P["s3"] - 0.5, P["yn"] - P["hp"] - 1,
                     P["xn"] - P["tn0"] - P["wn"] - GAPN,      # зазор шейки до пластины
                     P["yn"] - P["wn"] - P["hp"] - GAPN,      # горизонтальная шейка не сливается с площадкой
                     (P["Ltr2"] - 1.0) if (LFIX and "Ltr2" in P) else 1.0,   # lfix: участок Ltr2 не исчезает
                     P["xn"] - 0.2 - P["tp"],                  # площадка питания не касается пластины
                     P["tp"] - 0.15 - P["tn0"],                # шейка начинается на площадке питания
                     P["w3"] / 2 + P["s3"] + 2 - P["hp"],
                     P["Lb"] - P["ec"] - 3 - x0 - P["L3"] - P["s3"], P["L3"] + P["s3"] - P["xn"] - 0.5,
                     P["Lb"] - 30 - P["xf"], P["xf"] - 1 - P["Lsl"], P["wcen"] - P["wm"] - 2, W2 - 2 - P["wcen"] / 2 - P["ws"]])


def valid(P):
    if P.get("sleeve", 0) > 0:                              # рукавный диполь: геометрическая совместимость
        return margins(P).min() >= 0
    Lb, Wc = P["Lb"], P.get("Wc", P["Wb"])
    rc = (P["d_t"] - P["m_w"]) / (2 * (P["nl"] - 1))
    return not (P["x_t"] < P["xb3"] + P["wb3"] + 1 or P["x_t"] + P["d_t"] + 3 > Lb - 2
                or (P["Lge"] + 2 > Lb - P["L9f"] and P["Wb"] / 2 - P["wf"] < Wc / 2 + 3)
                or Wc > P["Wb"] or P["xb3"] + P["wb3"] > Lb - P["L9f"] - 2 and P["Wb"] / 2 - P["wf"] < Wc / 2 + 3
                or P["Lge"] < P["xb3"] + P["wb3"] or P["w9"] > P["Wb"] - 2 * P["wf"] - 1
                or rc < P["m_w"] / 2 + 0.2 or P["x_t"] + P["m_w"] / 2 - rc < P["xb3"] + P["wb3"] + 0.3
                or P["m_a"] / 2 > (Wc / 2 - P["we"] - 0.8 if P["x_t"] < P["Lge"] else P["Wb"] / 2 - P["wf"] - 1)
                or P["iy1"] >= P["rcl"] or P["xb3"] < P["xcl"] + P["rlob"] + 0.5
                or (P.get("b3L", 0) > 0 and (P["xv"] < P["L_tip"] + 1.5 or P["xv"] > P["x_t"] - 1.0 or P["b3L"] > P["Wb"] / 2 - 1))
                or (P.get("trap2p", 0) > 0 and (P["x9"] < P["x_t"] + P["gt"] + 0.3 or P["x9"] > P["Lb"] - 5))
                or (P.get("Lgb", 0) > 0 and P.get("Lgb", 0) > P["Lb"] - P["L9f"] - 3 and False))


def q_ant(P, f, s, f0=0.92):
    """Q (Yaghjian-Best) антенны у перехода питания: S11 переносится через SMA и участки микрополоски."""
    c = 299.792458; h, er = P["t_sub"], P["eps"]

    def ms(w):
        u = w / h
        ee = (er + 1) / 2 + (er - 1) / 2 / np.sqrt(1 + 12 / u) + (0.04 * (1 - u) ** 2 * (er - 1) / 2 if u < 1 else 0)
        z = 60 / np.sqrt(ee) * np.log(8 / u + u / 4) if u <= 1 else 120 * np.pi / (np.sqrt(ee) * (u + 1.393 + 0.667 * np.log(u + 1.444)))
        return z, ee
    xv = P["xf"] + P["g"] + P["tp"] / 2
    sec = [(P[kw], P[kL]) for kL, kw in (("Ltr", "wtr"), ("Ltr2", "wtr2"), ("Ltr3", "wtr3"), ("Ltr4", "wtr4"), ("Ltr5", "wtr5"), ("Ltr6", "wtr6")) if P.get(kL, 0) > 0]
    Lt = sum(L for w, L in sec)
    Zp = 50 * (1 + s) / (1 - s)
    b = 2 * np.pi * f * np.sqrt(2.1) / c * 7.5
    Z = 50 * (Zp - 1j * 50 * np.tan(b)) / (50 - 1j * Zp * np.tan(b))
    for w, L in [(P["wm"], xv - Lt)] + sec[::-1]:
        z0, ee = ms(w); b = 2 * np.pi * f * np.sqrt(ee) / c * L
        Z = z0 * (Z - 1j * z0 * np.tan(b)) / (z0 - 1j * Z * np.tan(b))
    R, X = Z.real, Z.imag; wv = 2 * np.pi * f
    Q = wv / (2 * R) * np.sqrt(np.gradient(R, wv) ** 2 + (np.gradient(X, wv) + np.abs(X) / wv) ** 2)
    return float(np.interp(f0, f, Q))


def evaluate(xs):
    """Пакет точек -> список векторов r (None для отказа/недопустимых)."""
    des, idx = [], []
    for x in xs:
        P = P_of(x)
        if not valid(P):
            idx.append(None); continue
        cnt[0] += 1; t = "%s_%03d" % (TAG, cnt[0])
        while True:                                         # кэш по имени — только если та же геометрия
            mj = gl.ROOT / "runs" / t / "metrics.json"
            if not (gl.ROOT / "results" / (t + ".json")).exists():
                break
            if mj.exists() and (gl.ROOT / "runs" / t / "s11.npz").exists():
                old = json.load(open(mj, encoding="utf-8"))["params"]
                if all(abs(float(old.get(k, 0)) - float(P[k])) < 1e-9 for k in X):
                    break
            t += "b"
        des.append((t, P)); idx.append(t)
        for j, (ck, cv) in enumerate(CORN):
            des.append(("%sc%d" % (t, j + 1), dict(P, **{ck: cv})))
    res = pool.run(des)
    out = []
    for t in idx:
        if t is None or not res[t].get("ok") or not all(res["%sc%d" % (t, j + 1)].get("ok") for j in range(len(CORN))):
            out.append(None); continue
        if not all((gl.ROOT / "runs" / tt / "s11.npz").exists() for tt in [t] + ["%sc%d" % (t, j + 1) for j in range(len(CORN))]):
            out.append(None); continue                      # результат есть, а файлов нет (гонка) — как отказ
        f, s = s11(t)
        if NET and TRAP:                                    # двухпорт: пробка L||C + цепь, стандартные номиналы
            d2 = np.load(gl.ROOT / "runs" / t / "s11.npz"); Z = MT.s2z(d2["S"]); fz = d2["f"] * 1e9
            Z2 = np.array([[np.interp(FB * 1e9, fz, Z[:, i, j].real) + 1j * np.interp(FB * 1e9, fz, Z[:, i, j].imag)
                            for j in range(2)] for i in range(2)]).transpose(2, 0, 1)
            if FIXNET[0] is not None:
                vs = FIXNET[0]; vc = np.exp(NETV[0])
            else:
                if NETV[0] is None:
                    c0, v0 = MT.fit_trap(NETX, FB * 1e9, Z2); NETV[0] = np.log(v0)
                c1, vc = MT.fit_trap(NETX, FB * 1e9, Z2, x0=np.exp(NETV[0]))
                cs, vs = MT.snap_trap(NETX, vc, FB * 1e9, Z2)
            Zm = MT.apply(NETX, vs[2:], MT.zin_trap(Z2, FB * 1e9, vs[0], vs[1]), FB * 1e9)
            gm = np.abs((Zm - 50) / (Zm + 50)); NETS[t] = vs; NETC[t] = vc
            out.append(gm ** (PW / 2)); continue
        if NET:                                             # антенна + цепь с подобранными номиналами
            Za = 50 * (1 + s) / (1 - s); fz = f * 1e9
            Zb = np.interp(FB * 1e9, fz, Za.real) + 1j * np.interp(FB * 1e9, fz, Za.imag)
            cost = lambda lv: MT.vswr(MT.apply(NET, np.exp(lv), Zb, FB * 1e9)).max()
            if NETV[0] is None:
                c0, v0 = MT.fit(NET, FB * 1e9, Zb); NETV[0] = np.log(v0)
            if FIXNET[0] is not None:                       # производные: цепь не трогаем
                vs = FIXNET[0]; r1 = None
            else:
                r1 = _min(cost, NETV[0], method="Nelder-Mead", options=dict(maxiter=1500, xatol=1e-4, fatol=1e-5))
                cs, vs = MT.snap(NET, np.exp(r1.x), FB * 1e9, Zb)      # стандартные номиналы
            Zm = MT.apply(NET, vs, Zb, FB * 1e9); gm = np.abs((Zm - 50) / (Zm + 50))
            NETS[t] = vs; NETC[t] = np.exp(r1.x) if r1 is not None else np.exp(NETV[0])
            out.append(gm ** (PW / 2)); continue
        g = np.abs(s); v = (1 + g) / (1 - np.minimum(g, 0.999))
        extra = []
        for w, (lo, hi), fc in ((WF1, W1R, 0.92), (WF2, W2R, 1.795)):
            if w > 0:                                       # притяжение резонанса к центру полосы
                m = (f >= lo) & (f <= hi); fr = f[m][np.argmin(v[m])]
                extra.append(w * np.log(fr / fc))
        try:
            _mj = json.load(open(gl.ROOT / "runs" / t / "metrics.json", encoding="utf-8"))
            TILT[t] = _mj.get("tilt", {}); EFF[t] = _mj.get("eff", {})
        except Exception:
            TILT[t] = {}; EFF[t] = {}
        if WE > 0:                                          # штраф за излучательный КПД ниже e0 (потерные резонансы в полосе)
            extra += [WE * max(0.0, (E08 if float(k) < 1.3 else E0) - (EFF[t].get(k, (0.0, 0.0))[0])) for k in TK]
        if WH > 0:                                          # штраф только за точки хуже целевого КСВН (худшая точка важнее среднего)
            extra += list(WH * np.maximum(0.0, np.interp(FB, f, g) - GH))
        if WT > 0:                                          # штраф за наклон луча вниз (к разъёму) при вертикальной установке
            extra += [WT * max(0.0, TT - TILT[t].get(k, -10.0)) / 10 for k in TK]
        cw = [1.0, 1.0]
        for j in range(len(CORN)):                          # углы допусков: |Г| в полосах + штраф за КСВН > vt
            fc, sc = s11("%sc%d" % (t, j + 1)); gc = np.interp(FB, fc, np.abs(sc))
            extra += list(WC * gc)
            if WH > 0:
                extra += list(WH * np.maximum(0.0, gc - GH))
            vc = (1 + gc) / (1 - np.minimum(gc, 0.999))
            cw = [max(cw[0], vc[FB < 1.3].max()), max(cw[1], vc[FB > 1.3].max())]
            if WE > 0 and WEC:                              # КПД и в углах допусков (потерный резонанс сдвигается с eps)
                try:
                    ec = json.load(open(gl.ROOT / "runs" / ("%sc%d" % (t, j + 1)) / "metrics.json", encoding="utf-8")).get("eff", {})
                except Exception:
                    ec = {}
                extra += [WE * max(0.0, E0 - ec.get(k, (0.0, 0.0))[0]) for k in TK]
                EFF[t] = {k: (min(EFF[t].get(k, (1.0, 1.0))[0], ec.get(k, (0.0, 0.0))[0]), 0.0) for k in TK}
        if CORN:
            CW[t] = cw
        if WQ > 0:                                          # минимизация добротности антенны (полосу B8 потом даёт линия)
            QQ[t] = q_ant(gl_params(t), f, s)
            extra += [WQ * max(0.0, QQ[t] - QT)]
        out.append(np.r_[np.interp(FB, f, g) * np.where(FB < 1.3, W8, 1.0), extra])
    return out, idx


WF1, WF2 = float(A.get("wf1", 0)), float(A.get("wf2", 0))
NLAM = int(A.get("nlam", 3))
LFAC = float(A.get("lfac", 4.0))                             # шаг сетки lam между кандидатами (nlam=12 lfac=2 — весь пул)
W1R = tuple(map(float, A.get("w1r", "0.75,1.35").split(",")))   # окна поиска резонансов для притяжения
W2R = tuple(map(float, A.get("w2r", "1.5,2.3").split(",")))
WT, TT = float(A.get("wt", 0)), float(A.get("tt", 0))       # вес штрафа за наклон и порог, дБ
WH = float(A.get("wh", 0)); VT = float(A.get("vt", 1.45)); GH = (VT - 1) / (VT + 1)   # штраф за КСВН > vt
VT8, VT3 = float(A.get("vt8", VT)), float(A.get("vt3", VT))                         # раздельные цели по полосам
GH = np.where(FB < 1.3, (VT8 - 1) / (VT8 + 1), (VT3 - 1) / (VT3 + 1))
CORN = [(c.split(":")[0], float(c.split(":")[1])) for c in A["corners"].split(",")] if "corners" in A else []   # напр. t_sub:0.9,t_sub:1.1
WC = float(A.get("wc", 1.0)); CW = {}
WE, E0 = float(A.get("we", 0)), float(A.get("e0", 0.86)); EFF = {}   # вес и порог излучательного КПД
E08 = float(A.get("e08", E0))                                # отдельный порог КПД для B8 (не платить потерями за Q)
WQ, QT, W8 = float(A.get("wq", 0)), float(A.get("qt", 4.0)), float(A.get("w8", 1.0)); QQ = {}   # цель «Q антенны», вес |Г| в B8


def gl_params(t):
    return dict(gl.SLEEVE, **json.load(open(gl.ROOT / "runs" / t / "metrics.json", encoding="utf-8"))["params"])
WEC = int(A.get("wec", 0))                                   # 1 - штраф КПД и для углов допусков
TK = ["0.880", "0.920", "0.960", "1.710", "1.795", "1.880"]
TILT = {}


NETS, NETC = {}, {}
FIXNET = [None]


def rep(r, t=None):
    ex = r[len(FB):]; r = r[:len(FB)]
    if NET:
        g = r ** (2 / PW); v = (1 + g) / (1 - np.minimum(g, 0.999))
        return "J=%.5f  с цепью: B8 %.3f  B3 %.3f" % (float(r @ r), v[FB < 1.3].max(), v[FB > 1.3].max())
    v = (1 + r) / (1 - np.minimum(r, 0.999))
    J = float(r @ r + ex @ ex)
    s = "J=%.4f  B8 %.2f  B3 %.2f" % (J, v[FB < 1.3].max(), v[FB > 1.3].max())
    nwf = int(WF1 > 0) + int(WF2 > 0)
    if nwf:
        s += "  рез.%s" % " ".join("%+.3f" % e for e in ex[:nwf])
    if t in CW:
        s += "  худш. угол B8 %.2f B3 %.2f" % tuple(CW[t])
    if t in QQ:
        s += "  Q=%.2f" % QQ[t]
    if EFF.get(t):
        s += "  КПДизл.мин %.0f%%" % (100 * min(v[0] for v in EFF[t].values()))
    tl = TILT.get(t) or {}
    if tl:
        s += "  накл. B8 %+.1f B3 %+.1f дБ" % (min(tl.get(k, 0) for k in TK[:3]), min(tl.get(k, 0) for k in TK[3:]))
    return s


x = np.array([B[k] for k in X]); x = np.clip(x, LO, HI)
(r,), (t0,) = evaluate([x])
log("старт", t0, rep(r, t0), dict(zip(X, np.round(x, 2))))
if NET:
    NETV[0] = np.log(NETC[t0]); log("   цепь (стандартные номиналы):", ("пробка L %.1f нГн || C %.2f пФ; " % tuple(NETS[t0][:2]) + MT.fmt(NET, NETS[t0][2:])) if TRAP else MT.fmt(NET, NETS[t0]))
BEST_T = [t0]
lam, NJ, Jm, fresh = 1.0, int(A.get("nj", 4)), None, False
for it in range(int(A.get("it", 12))):
    if Jm is None or it % NJ == 0:
        pts = []
        for i in range(len(X)):
            e = np.zeros(len(X))
            for hh in (H[i], -H[i], H[i] / 2, -H[i] / 2, H[i] / 4, -H[i] / 4):   # вперёд, назад, мельче — что допустимо
                e[i] = hh
                if LO[i] <= x[i] + hh <= HI[i] and valid(P_of(x + e)):
                    break
            pts.append(x + e)
        if NET:
            FIXNET[0] = NETS[BEST_T[0]]
        rr, _ = evaluate(pts)
        FIXNET[0] = None
        Jm = np.zeros((len(r), len(X)))
        for i, ri in enumerate(rr):
            if ri is not None:
                Jm[:, i] = (ri - r) / (pts[i][i] - x[i])
        fresh = True
        log("якобиан: чувствительность J по параметрам", {k: round(float(2 * r @ Jm[:, i] * H[i]), 4) for i, k in enumerate(X)})
    D = np.diag(H ** -2)                                    # масштаб: шаг h считается «единицей»
    g = Jm.T @ r; Hs = Jm.T @ Jm
    cands = []
    for lm in [lam * LFAC ** (i - (NLAM - 1) // 2) for i in range(NLAM)]:   # кандидаты шага (nlam=6 — для кластера)
        Am = Hs + lm * (np.diag(np.diag(Hs)) + 1e-9 * np.eye(len(X)) + 1e-3 * D * (r @ r))
        d = -np.linalg.solve(Am, g)
        xn = np.clip(x + d, LO, HI)
        if not valid(P_of(xn)) and B.get("sleeve", 0) > 0:  # ограничения линейны: минимум модели внутри допустимой области
            q = minimize(lambda d: 0.5 * d @ Am @ d + g @ d, np.zeros(len(X)), jac=lambda d: Am @ d + g, method="SLSQP",
                         bounds=list(zip(LO - x, HI - x)), constraints=[dict(type="ineq", fun=lambda d: margins(P_of(x + d)) - 1e-3)],
                         options=dict(maxiter=500, ftol=1e-14))
            d = q.x; xn = np.clip(x + d, LO, HI)
        for _ in range(6):                                  # недопустимую геометрию — укоротить шаг
            if valid(P_of(xn)):
                break
            d *= 0.5; xn = np.clip(x + d, LO, HI)
        if all(np.abs(xn - c[1]).max() > 1e-4 for c in cands):   # одинаковые проекции не считать дважды
            cands.append((lm, xn))
    rr, tags = evaluate([c[1] for c in cands])
    best = None
    for (lm, xn), rn, t in zip(cands, rr, tags):
        if rn is None:
            log("  lam=%.3g отказ/недопустимо" % lm); continue
        log("  lam=%.3g %s %s" % (lm, t, rep(rn, t)))
        if best is None or rn @ rn < best[1] @ best[1]:
            best = (lm, rn, xn, t)
    if best is not None and best[1] @ best[1] < r @ r:
        lm, rn, xn, t = best
        dx = xn - x; dr = rn - r
        Jm = Jm + np.outer(dr - Jm @ dx, dx) / (dx @ dx)    # Бройден
        x, r, lam, fresh = xn, rn, max(lm / 2, 1e-4), False
        BEST_T[0] = t
        if NET:
            NETV[0] = np.log(NETC[t]); log("   цепь (стандартные номиналы):", ("пробка L %.1f нГн || C %.2f пФ; " % tuple(NETS[t][:2]) + MT.fmt(NET, NETS[t][2:])) if TRAP else MT.fmt(NET, NETS[t]))
        log("ит %d принят %s %s" % (it + 1, t, rep(r, t)), dict(zip(X, np.round(x, 2))))
    else:
        lam *= 8
        if not fresh:
            Jm = None                                       # устаревший (Бройден) якобиан — пересчитать
        log("ит %d без улучшения, lam -> %.3g" % (it + 1, lam))
json.dump(dict(P_of(x), **({"net": NET, "netv": list(map(float, NETS.get(BEST_T[0], np.exp(NETV[0]))))} if NET else {})),
          open(gl.ROOT / (TAG + "_best.json"), "w"), indent=1)
log("ЛУЧШЕЕ", BEST_T[0], rep(r, BEST_T[0]), dict(zip(X, np.round(x, 2)))); log("DONE")
