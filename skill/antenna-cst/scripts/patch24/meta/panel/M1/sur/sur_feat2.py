# -*- coding: utf-8 -*-
"""Признаки суррогата МП-1, вариант 2: ближнее поле мод u, v через краевое поле.
На плоскости верха патча (z = 0) касательное E есть только снаружи кромки: E_t = n * V(s) * g(d),
V(s) = sigma_m на ближайшей точке кромки (sigma_u = sin(pi x/a) + sin(pi y/a), sigma_v = sin(pi x/a) - sin(pi y/a)),
n - направление от ближайшей точки кромки наружу, g(d) = (2/pi) hf/(d^2 + hf^2) (интеграл 1, hf = 8 мм).
Над плоскостью (z > 0) каждая касательная компонента продолжается интегралом Пуассона z/(2 pi R^3).
Признаки для кольца i (поле усреднено по площади контура кольца в плоскости меди z = gm + tm):
  U_m = sum alpha |<E_t>|^2 / W_m, alpha вдоль местных осей a^2 b; G_m = то же * (сторона/зазор);
  B_m = tm * int_плата |E_t|^2 dA (на середине платы) / W_m;  R_m = sum alpha <E_t>.e_m sin(k H) / sqrt(W_m);
  L_m = протяжённость меди вдоль диагонали моды."""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\meta")
import mslib  # noqa: E402

A_P, C_P, H_P = 40.1, 8.9, 8.0
HF = 8.0
DXS = 1.0
K0 = 2 * np.pi * 2.45 / 299.792458
EU = {"u": np.array([1.0, 1.0]) / np.sqrt(2), "v": np.array([1.0, -1.0]) / np.sqrt(2)}
a2 = A_P / 2
POLY = np.array([(-a2, -a2), (a2 - C_P, -a2), (a2, -a2 + C_P), (a2, a2), (-a2 + C_P, a2), (-a2, a2 - C_P)])


def sig(m, x, y):
    s = np.sin(np.pi * x / A_P)
    t = np.sin(np.pi * y / A_P)
    return s + t if m == "u" else s - t


def _inside(x, y):
    ins = (np.abs(x) <= a2) & (np.abs(y) <= a2)
    ins &= ~((a2 - x) + (y + a2) < C_P)
    ins &= ~((x + a2) + (a2 - y) < C_P)
    return ins


def _nearest(px, py):
    best_d = np.full(px.shape, 1e9)
    bx = np.zeros(px.shape)
    by = np.zeros(px.shape)
    n = len(POLY)
    for i in range(n):
        x1, y1 = POLY[i]
        x2, y2 = POLY[(i + 1) % n]
        dx, dy = x2 - x1, y2 - y1
        t = np.clip(((px - x1) * dx + (py - y1) * dy) / (dx * dx + dy * dy), 0, 1)
        qx, qy = x1 + t * dx, y1 + t * dy
        d = np.hypot(px - qx, py - qy)
        sel = d < best_d
        best_d[sel], bx[sel], by[sel] = d[sel], qx[sel], qy[sel]
    return best_d, bx, by


# источники: касательное поле снаружи патча на z = 0
_g = np.arange(-a2 - 40 + DXS / 2, a2 + 40, DXS)
SX, SY = np.meshgrid(_g, _g, indexing="ij")
SX, SY = SX.ravel(), SY.ravel()
_out = ~_inside(SX, SY)
SX, SY = SX[_out], SY[_out]
_d, _bx, _by = _nearest(SX, SY)
_nx, _ny = (SX - _bx) / np.maximum(_d, 1e-9), (SY - _by) / np.maximum(_d, 1e-9)
_gd = (2 / np.pi) * HF / (_d ** 2 + HF ** 2)
SRC = {}
for _m in ("u", "v"):
    V = sig(_m, _bx, _by)
    SRC[_m] = (V * _gd * _nx * DXS * DXS, V * _gd * _ny * DXS * DXS)
# энергия моды
_pg = np.arange(-a2 + 0.25, a2, 0.5)
_PX, _PY = np.meshgrid(_pg, _pg, indexing="ij")
_PX, _PY = _PX.ravel(), _PY.ravel()
_pin = _inside(_PX, _PY)
W = {m: float(np.sum(sig(m, _PX[_pin], _PY[_pin]) ** 2) * 0.25) for m in ("u", "v")}


def etan(m, x, y, z):
    x = np.atleast_1d(x)[:, None]
    y = np.atleast_1d(y)[:, None]
    R3 = ((x - SX[None, :]) ** 2 + (y - SY[None, :]) ** 2 + z * z) ** 1.5
    k = z / (2 * np.pi * R3)
    ex, ey = SRC[m]
    return np.stack([np.sum(k * ex[None, :], axis=1), np.sum(k * ey[None, :], axis=1)], axis=1)


def full(P):
    f = dict(mslib.PL.DEFAULT)
    f.update(mslib.BASE)
    f.update(mslib.MS_DEFAULT)
    f.update(P)
    return f


def features(P, n=4):
    F = full(P)
    am, amy, pm, pmy = mslib._dims(F)
    th = np.radians(float(F.get("rot") or 0.0))
    c, s = np.cos(th), np.sin(th)
    tm, gm = float(F["tm"]), float(F["gm"])
    zr = gm + tm if F["ms_side"] > 0 else gm
    Hg = H_P + zr
    gx, gy = max(pm - am, 0.05), max(pmy - amy, 0.05)
    rp = mslib.ring_polys(F)
    rings = []
    for nm, o, i, (xc, yc) in rp:
        o = np.array(o)
        lx = (o[:, 0] - xc) * c + (o[:, 1] - yc) * s
        ly = -(o[:, 0] - xc) * s + (o[:, 1] - yc) * c
        a, b = lx.max() - lx.min(), ly.max() - ly.min()
        u = (np.arange(n) + 0.5) / n - 0.5
        U_, V_ = np.meshgrid(u * a, u * b, indexing="ij")
        U_, V_ = U_.ravel(), V_.ravel()
        rings.append((xc + U_ * c - V_ * s, yc + U_ * s + V_ * c, a, b))
    allx = np.concatenate([r[0] for r in rings])
    ally = np.concatenate([r[1] for r in rings])
    S = float(F["Sm"])
    gb = np.arange(-S / 2 + 1.5, S / 2, 3.0)
    BX, BY = np.meshgrid(gb, gb, indexing="ij")
    feat = {}
    for m in ("u", "v"):
        E = etan(m, allx, ally, zr)
        U = G = R = 0.0
        k = 0
        per = []
        for (xs, ys, a, b) in rings:
            e = E[k:k + len(xs)].mean(axis=0)
            k += len(xs)
            el = np.array([e[0] * c + e[1] * s, -e[0] * s + e[1] * c])
            al = np.array([a * a * b, b * b * a]) / 1000.0
            gl = np.array([a / gx, b / gy])
            pl = al * el
            U += float(np.sum(pl * el))
            G += float(np.sum(pl * el * gl))
            p = np.array([pl[0] * c - pl[1] * s, pl[0] * s + pl[1] * c])
            R += float(p @ EU[m]) * np.sin(K0 * Hg)
            per.append(float(np.sum(pl * el)))
        Eb = etan(m, BX.ravel(), BY.ravel(), gm + tm / 2)
        B = tm * float(np.sum(Eb ** 2)) * 9.0
        feat[m] = dict(U=U / W[m] * 1e3, G=G / W[m] * 1e3, R=R / np.sqrt(W[m]) * 1e2, B=B / W[m] * 1e3, per=per)
    pts = np.array([p for _, o, _, _ in rp for p in o])
    for m in ("u", "v"):
        feat[m]["L"] = float(np.ptp(pts @ EU[m]))
    feat.update(nr=len(rp), span=(int(F["Nm"]) - 1) * pm + am, gm=gm, tm=tm, am=am, amy=amy, pm=pm, pmy=pmy, Hg=Hg,
                rot=float(F.get("rot") or 0), ccut=int(F.get("ccut") or 0), cm=float(F.get("cm") or 0),
                Nm=int(F["Nm"]), Sm=S, cscale=float(F.get("cscale") or 0))
    return feat


if __name__ == "__main__":
    import json
    import os
    D = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sur_data.json"), encoding="utf-8"))
    print("W_u %.1f W_v %.1f, источников %d" % (W["u"], W["v"], len(SX)))
    for r in D:
        if r["p"]["ms"] != 1 or r["tag"] not in sys.argv[1:] and len(sys.argv) > 1:
            continue
        P = {k: v for k, v in r["p"].items() if v is not None}
        f = features(P)
        print("%-18s Uu %7.3f Uv %7.3f | Gu %7.3f Gv %7.3f | Ru %+7.3f Rv %+7.3f | Bu %6.3f Bv %6.3f | Lu %5.1f Lv %5.1f | "
              "df %+4.0f %+4.0f" % (
                  r["tag"], f["u"]["U"], f["v"]["U"], f["u"]["G"], f["v"]["G"], f["u"]["R"], f["v"]["R"], f["u"]["B"],
                  f["v"]["B"], f["u"]["L"], f["v"]["L"], 1000 * (r.get("fu", 0) - 2.350), 1000 * (r.get("fv", 0) - 2.538)))
