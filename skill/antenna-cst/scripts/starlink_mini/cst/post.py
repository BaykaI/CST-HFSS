# -*- coding: utf-8 -*-
"""Обработка ячейки: линейные порты, идеальный мост 90° (полное отражение, утечка), эллиптичность, потери.
  post.py tag [tag2 ...]

2 порта (раскладки T, G, G2, X): порт 1 - щель A, порт 2 - щель B.
4 порта (раскладка XD): порты 1, 2 - щель A (противофазная пара), 3, 4 - щель B. Идеальные делители 180°:
  v_A = (1, -1, 0, 0)/√2, v_B = (0, 0, 1, -1)/√2; синфазная составляющая пары считается поглощённой в нагрузке делителя
  и входит в полное отражение (консервативно).
Мост взаимный: возбуждение a = (v_A + s·j·v_B)/√2, s = ±1. Отражённая волна b = S·a, полное e = |b| (точно, без условия
S12 = S21). Какой знак s даёт RHCP, определяется по излучённому полю (E_R = (Eθ + jEφ)/√2, IEEE, e^{jωt}, волна от решётки;
Eθ ∝ S_TM, Eφ ∝ S_TE). Для 2-портовых раскладок это s = +1 (проверено по ДН фрагмента решётки)."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\starlink_mini\cst")


def load(tag):
    d = ROOT / "runs" / tag
    z = np.load(d / "data.npz")
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    return z, m


def g(z, a, b):
    for k in ("S%d%d_%d%d" % (a, 1, b, 1), "S%d_%d" % (a, b)):
        if k in z:
            return z[k]
    raise KeyError((a, b, list(z.keys())))


def fl(z, mode, port):
    for k in ("SZmax%d_%d1" % (mode, port), "SZmax%d_%d" % (mode, port)):
        if k in z:
            return z[k]
    raise KeyError((mode, port, list(z.keys())))


def vs(x):
    x = np.abs(x)
    return (1 + x) / (1 - np.minimum(x, 0.999))


def nports(z):
    try:
        g(z, 3, 3)
        return 4
    except KeyError:
        return 2


F0NET = 12.6


def net_s(net, f):
    """S-параметры (50 Ом) цепи из отрезков линий net = [(z, θ° на F0NET), ...] от нагрузки к источнику.
    Возвращает n11 (со стороны источника), n21 = n12, n22 (со стороны нагрузки) - массивы по частоте."""
    A = np.ones_like(f, dtype=complex); B = np.zeros_like(f, dtype=complex)
    C = np.zeros_like(f, dtype=complex); D = np.ones_like(f, dtype=complex)
    for z0, th in reversed(list(net)):               # от источника к нагрузке: последняя секция первая
        t = np.radians(th) * f / F0NET
        a, b_, c, d = np.cos(t), 1j * z0 * np.sin(t), 1j * np.sin(t) / z0, np.cos(t)
        A, B, C, D = A * a + B * c, A * b_ + B * d, C * a + D * c, C * b_ + D * d
    den = A + B / 50 + C * 50 + D
    return (A + B / 50 - C * 50 - D) / den, 2 / den, (-A + B / 50 - C * 50 + D) / den


def embed(S, T, net, f):
    """Одинаковая цепь на каждом порту: S' = n11·I + n21²·S·(I - n22·S)^-1, T' = n21·T·(I - n22·S)^-1."""
    n = len(S)
    n11, n21, n22 = net_s(net, f)
    Sm = np.array([[S[i][j] for j in range(n)] for i in range(n)]).transpose(2, 0, 1)      # [f, i, j]
    I = np.eye(n)[None, :, :]
    M = np.linalg.inv(I - n22[:, None, None] * Sm)
    S2 = n11[:, None, None] * I + (n21 ** 2)[:, None, None] * np.matmul(Sm, M)
    out_s = [[S2[:, i, j] for j in range(n)] for i in range(n)]
    out_t = []
    for Tm in T:
        Tv = np.array(Tm).T[:, None, :]                                                       # [f, 1, k]
        out_t.append([np.matmul(Tv, M)[:, 0, k] * n21 for k in range(n)])
    return out_s, out_t


def analyze(tag, net=None):
    z, m = load(tag)
    f = z["f"]
    n = nports(z)
    S = [[g(z, i + 1, j + 1) for j in range(n)] for i in range(n)]          # S[i][j]: выход i, вход j
    if net is not None and len(net):
        try:
            T0 = [[fl(z, 1, k + 1) for k in range(n)], [fl(z, 2, k + 1) for k in range(n)]]
        except KeyError:
            T0 = []
        S, T1 = embed(S, T0, net, f)
        z = dict(z)
        for k in range(n):
            if T1:
                z["SZmax1_%d1" % (k + 1)], z["SZmax2_%d1" % (k + 1)] = T1[0][k], T1[1][k]
    r2 = np.sqrt(2)
    V = [[1 / r2, -1 / r2, 0, 0], [0, 0, 1 / r2, -1 / r2]] if n == 4 else [[1, 0], [0, 1]]
    Se = [[sum(V[i][k] * S[k][l] * V[j][l] for k in range(n) for l in range(n)) for j in range(2)] for i in range(2)]
    out = dict(f=f, s11=Se[0][0], s22=Se[1][1], s12=Se[0][1], s21=Se[1][0], nports=n)
    try:
        TE = [fl(z, 1, k + 1) for k in range(n)]
        TM = [fl(z, 2, k + 1) for k in range(n)]
        have_f = True
    except KeyError as e:
        out["err"] = str(e)
        have_f = False
    res = {}
    for s in (1, -1):
        a = [(V[0][k] + s * 1j * V[1][k]) / r2 for k in range(n)]
        b = [sum(S[i][k] * a[k] for k in range(n)) for i in range(n)]
        e = np.sqrt(sum(np.abs(q) ** 2 for q in b))
        own = sum(a[i] * b[i] for i in range(n))                               # на свой вход моста
        ao = [(V[0][k] - s * 1j * V[1][k]) / r2 for k in range(n)]
        leak = sum(ao[i] * b[i] for i in range(n))                             # в соседний вход моста
        d = dict(s=s, e=e, own=own, leak=leak, sig=np.maximum(e ** 2 - np.abs(own) ** 2 - np.abs(leak) ** 2, 0.0))
        if have_f:
            Et = sum(a[k] * TM[k] for k in range(n))
            Ep = sum(a[k] * TE[k] for k in range(n))
            ER, EL = (Et + 1j * Ep) / r2, (Et - 1j * Ep) / r2
            d.update(ER=ER, EL=EL, rad=np.abs(Et) ** 2 + np.abs(Ep) ** 2)
        res[s] = d
    sR = 1
    if have_f:
        band = (f >= 10.7) & (f <= 14.5)
        sR = 1 if np.mean(np.abs(res[1]["ER"][band]) ** 2 - np.abs(res[1]["EL"][band]) ** 2) >= 0 else -1
    out["sR"] = sR
    for nm, s in (("R", sR), ("L", -sR)):
        d = res[s]
        out["e" + nm], out["g" + nm], out["iso" + nm], out["sig" + nm] = d["e"], d["own"], d["leak"], d["sig"]
        if have_f:
            co, xp = (d["ER"], d["EL"]) if nm == "R" else (d["EL"], d["ER"])
            ar = (np.abs(co) + np.abs(xp)) / np.maximum(np.abs(np.abs(co) - np.abs(xp)), 1e-12)
            out["AR_" + nm] = 20 * np.log10(ar)
            out["KE_" + nm] = 1 / ar
            out["co_" + nm], out["x_" + nm] = co, xp
            out["xpol_" + nm] = 20 * np.log10(np.abs(xp) / np.maximum(np.abs(co), 1e-12))
            out["loss_" + nm] = 1 - d["e"] ** 2 - d["rad"]
    out["iso"] = out["isoR"]
    if have_f:
        for i in (0, 1):
            a = V[i]
            b = [sum(S[q][k] * a[k] for k in range(n)) for q in range(n)]
            rad = np.abs(sum(a[k] * TM[k] for k in range(n))) ** 2 + np.abs(sum(a[k] * TE[k] for k in range(n))) ** 2
            out["loss_%d" % (i + 1)] = 1 - sum(np.abs(q) ** 2 for q in b) - rad
    return out, m


def summary(tag):
    o, m = analyze(tag)
    f = o["f"]
    rx = (f >= 10.7) & (f <= 12.7)
    tx = (f >= 14.0) & (f <= 14.5)
    al = rx | tx
    db = lambda x: 20 * np.log10(np.abs(x).max() + 1e-12)
    s = "%-12s полное K: приём %.2f, передача %.2f | линейные A %.2f B %.2f | S21 %.1f / %.1f дБ | утечка %.1f / %.1f дБ" % (
        tag, vs(o["eR"])[rx].max(), vs(o["eL"])[tx].max(), vs(o["s11"])[al].max(), vs(o["s22"])[al].max(),
        db(o["s12"][rx]), db(o["s12"][tx]), db(o["isoR"][rx]), db(o["isoL"][tx]))
    if "KE_R" in o:
        s += " | КЭ приём %.2f, передача %.2f | потери до %.1f %%" % (
            o["KE_R"][rx].min(), o["KE_L"][tx].min(), 100 * max(o["loss_R"][rx].max(), o["loss_L"][tx].max()))
    if o["nports"] == 4:
        s += " | в нагрузках делителей до %.1f %%" % (100 * max(o["sigR"][rx].max(), o["sigL"][tx].max()))
    return s


if __name__ == "__main__":
    for t in sys.argv[1:]:
        print(summary(t))
