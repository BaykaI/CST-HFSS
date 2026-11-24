# -*- coding: utf-8 -*-
"""Признаки суррогата МП-1 (геометрия из mslib, сам mslib не меняется).
Ближнее поле мод патча u, v в квазистатике: заряд sigma_u = sin(pi x/a) + sin(pi y/a),
sigma_v = sin(pi x/a) - sin(pi y/a) на патче 40,1 со срезами 8,9 по (+x,-y)/(-x,+y), плюс изображение в земле (h 8).
Для каждого кольца: среднее по контуру кольца касательное поле <E_t> в плоскости меди колец (z = gm + tm),
поляризуемость кольца alpha ~ a^2 b (вдоль своей стороны a), признаки:
  U_m  = sum alpha |<E_t,m>|^2 / W_m                    (статическая нагрузка моды m, сдвиг частоты вниз)
  G_m  = sum alpha |<E_t,m>|^2 * a/зазор / W_m           (усиление связью соседних колец)
  R_m  = sum alpha <E_t,m>.e_m * sin(k H) / W_m^0.5      (знаковая добавка к излучающему моменту)
  B_m  = tm * int_плата (|E_t|^2 + |E_z|^2/eps) dA / W_m  (нагрузка диэлектриком платы)
W_m = int sigma_m^2 dA по патчу (запасённая энергия моды)."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402

A_P = 40.1
C_P = 8.9
H_P = 8.0          # верх меди патча над землёй
DX = 0.5
EPS = 4.5
K0 = 2 * np.pi * 2.45 / 299.792458   # 1/мм


def _patch_cells():
    xs = np.arange(-A_P / 2 + DX / 2, A_P / 2, DX)
    X, Y = np.meshgrid(xs, xs, indexing="ij")
    X, Y = X.ravel(), Y.ravel()
    # срез углов (+x,-y) и (-x,+y) катетом C_P
    cut = ((A_P / 2 - X) + (Y + A_P / 2) < C_P)
    cut |= ((X + A_P / 2) + (A_P / 2 - Y) < C_P)
    keep = ~cut
    return X[keep], Y[keep]


PX, PY = _patch_cells()
SIG = {"u": np.sin(np.pi * PX / A_P) + np.sin(np.pi * PY / A_P),
       "v": np.sin(np.pi * PX / A_P) - np.sin(np.pi * PY / A_P)}
W = {m: float(np.sum(SIG[m] ** 2) * DX * DX) for m in SIG}
EU = {"u": np.array([1, 1]) / np.sqrt(2), "v": np.array([1, -1]) / np.sqrt(2)}


def efield(m, x, y, z):
    """Поле моды m в точках (x, y) на высоте z над верхом патча (заряд на z = 0, изображение на z = -2h)."""
    x = np.atleast_1d(x)[:, None]
    y = np.atleast_1d(y)[:, None]
    s = SIG[m][None, :] * DX * DX
    E = np.zeros((x.shape[0], 3))
    for zz, sg in ((0.0, 1.0), (-2 * H_P, -1.0)):
        rx, ry, rz = x - PX[None, :], y - PY[None, :], z - zz
        r3 = (rx * rx + ry * ry + rz * rz) ** 1.5
        E[:, 0] += sg * np.sum(s * rx / r3, axis=1)
        E[:, 1] += sg * np.sum(s * ry / r3, axis=1)
        E[:, 2] += sg * np.sum(s * rz / r3, axis=1)
    return E


def full(P):
    f = dict(mslib.PL.DEFAULT)
    f.update(mslib.BASE)
    f.update(mslib.MS_DEFAULT)
    f.update(P)
    return f


def ring_samples(P, n=5):
    """Для каждого кольца: точки по площади контура (n x n в местных осях), центр, стороны, поворот."""
    F = full(P)
    am, amy, pm, pmy = mslib._dims(F)
    th = np.radians(float(F.get("rot") or 0.0))
    c, s = np.cos(th), np.sin(th)
    out = []
    for nm, o, i, (xc, yc) in mslib.ring_polys(F):
        o = np.array(o)
        # местные размеры кольца (с учётом cscale)
        lx = (o[:, 0] - xc) * c + (o[:, 1] - yc) * s
        ly = -(o[:, 0] - xc) * s + (o[:, 1] - yc) * c
        a, b = lx.max() - lx.min(), ly.max() - ly.min()
        u = (np.arange(n) + 0.5) / n - 0.5
        U, V = np.meshgrid(u * a, u * b, indexing="ij")
        U, V = U.ravel(), V.ravel()
        xs, ys = xc + U * c - V * s, yc + U * s + V * c
        out.append(dict(x=xs, y=ys, xc=xc, yc=yc, a=a, b=b, ca=c, sa=s))
    return F, out, (am, amy, pm, pmy)


def features(P):
    F, rs, (am, amy, pm, pmy) = ring_samples(P)
    tm, gm = float(F["tm"]), float(F["gm"])
    zr = gm + tm if F["ms_side"] > 0 else gm
    Hg = H_P + zr                      # высота меди колец над землёй
    gx, gy = max(pm - am, 0.05), max(pmy - amy, 0.05)   # зазоры по местным осям
    feat = {}
    for m in ("u", "v"):
        U = G = R = 0.0
        Ux = 0.0
        for r in rs:
            E = efield(m, r["x"], r["y"], zr)[:, :2].mean(axis=0)
            # в местные оси кольца
            el = np.array([E[0] * r["ca"] + E[1] * r["sa"], -E[0] * r["sa"] + E[1] * r["ca"]])
            al = np.array([r["a"] ** 2 * r["b"], r["b"] ** 2 * r["a"]]) / 1000.0
            gl = np.array([r["a"] / gx, r["b"] / gy])
            p_l = al * el
            U += float(np.sum(p_l * el))
            G += float(np.sum(p_l * el * gl))
            p = np.array([p_l[0] * r["ca"] - p_l[1] * r["sa"], p_l[0] * r["sa"] + p_l[1] * r["ca"]])
            R += float(p @ EU[m]) * np.sin(K0 * Hg)
            Ux += float(np.sum(al * el * el)) * (r["a"] * r["b"] / 144.0)
        # плата: сетка 3 мм по Sm x Sm на середине толщины
        S = float(F["Sm"])
        g = np.arange(-S / 2 + 1.5, S / 2, 3.0)
        BX, BY = np.meshgrid(g, g, indexing="ij")
        Eb = efield(m, BX.ravel(), BY.ravel(), gm + tm / 2)
        B = tm * float(np.sum(Eb[:, 0] ** 2 + Eb[:, 1] ** 2 + Eb[:, 2] ** 2 / EPS)) * 9.0
        feat[m] = dict(U=U / W[m], G=G / W[m], R=R / np.sqrt(W[m]), B=B / W[m] / 1000.0)
    # протяжённость меди вдоль диагоналей u и v (по вершинам наружных контуров)
    pts = np.array([p for _, o, _, _ in mslib.ring_polys(F) for p in o])
    for m in ("u", "v"):
        pr = pts @ EU[m]
        feat[m]["L"] = float(pr.max() - pr.min())
        feat[m]["Lx"] = float(np.ptp(pts[:, 0])) if m == "u" else float(np.ptp(pts[:, 1]))
    nr = len(rs)
    span = (int(F["Nm"]) - 1) * pm + am
    feat.update(nr=nr, span=span, gm=gm, tm=tm, am=am, amy=amy, pm=pm, pmy=pmy, Hg=Hg,
                rot=float(F.get("rot") or 0), ccut=int(F.get("ccut") or 0), cm=float(F.get("cm") or 0),
                Nm=int(F["Nm"]), Sm=float(F["Sm"]), cscale=float(F.get("cscale") or 0))
    return feat


if __name__ == "__main__":
    import json
    import os
    D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sur_data.json"), encoding="utf-8"))
    for r in D:
        if r["p"]["ms"] != 1:
            continue
        P = {k: v for k, v in r["p"].items() if v is not None}
        f = features(P)
        print("%-18s Uu %7.3f Uv %7.3f | Gu %7.3f Gv %7.3f | Ru %+7.3f Rv %+7.3f | Bu %6.3f Bv %6.3f | n %2d" % (
            r["tag"], f["u"]["U"], f["v"]["U"], f["u"]["G"], f["v"]["G"], f["u"]["R"], f["v"]["R"], f["u"]["B"], f["v"]["B"],
            f["nr"]))
