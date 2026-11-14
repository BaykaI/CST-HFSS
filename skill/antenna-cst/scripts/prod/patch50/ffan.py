# -*- coding: utf-8 -*-
"""Обработка выгрузки дальнего поля runs/<tag>/ff.npz: реализованное усиление, Людвиг-3 (x/y), сечения E/H, ширина ДН,
уровень кросс-поляризации, усиление IEEE (= реализованное / (1-|S11|^2))."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\prod\patch50")
import p50lib as L


def load(tag):
    d = L.RUNS / tag
    z = np.load(d / "ff.npz")
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    s = np.load(d / "s11.npz")
    grid = [tuple(p) for p in z["grid"]]; cuts = [tuple(p) for p in z["cuts"]]
    pts = grid + cuts; ng = len(grid)
    th = np.radians([p[0] for p in pts]); ph = np.radians([p[1] for p in pts])
    out = dict(freqs=[float(f) for f in z["freqs"]], f=s["f"], s11=s["s11"], tag=tag, per={})
    for k, fr in enumerate(out["freqs"]):
        Et, Ep = z["Et"][k], z["Ep"][k]
        G = z["G_%g" % fr]
        e2 = np.abs(Et) ** 2 + np.abs(Ep) ** 2
        cal = G[0] / e2[0]
        Ex = Et * np.cos(ph) - Ep * np.sin(ph); Ey = Et * np.sin(ph) + Ep * np.cos(ph)
        Gx, Gy = cal * np.abs(Ex) ** 2, cal * np.abs(Ey) ** 2
        mm_ = m["ff"]["%g" % fr]
        g11 = np.abs(np.interp(fr, s["f"], np.abs(s["s11"])))
        mis = 1 - g11 ** 2
        per = dict(G=G, Gx=Gx, Gy=Gy, gmax=10 * np.log10(G[:ng].max()), gz=10 * np.log10(G[0]), rad=mm_["rad"], tot=mm_["tot"],
                   mis=mis, dir_max=mm_["dir_max"])
        # сечения: phi=0 (xz) и phi=90 (yz), theta -180..180
        c = {}
        for p0, p1 in ((0, 180), (90, 270)):
            i1 = [ng + i for i, q in enumerate(cuts) if q[1] == p0]
            i2 = [ng + i for i, q in enumerate(cuts) if q[1] == p1]
            tt = np.concatenate([-np.array([cuts[i - ng][0] for i in i2])[::-1], np.array([cuts[i - ng][0] for i in i1])[1:]])
            idx = i2[::-1] + i1[1:]
            c[p0] = dict(theta=tt, G=G[idx], Gx=Gx[idx], Gy=Gy[idx])
        per["cuts"] = c
        out["per"][fr] = per
    # поляризация по зениту: какая из Gx/Gy главная
    p55 = out["per"][5.5]
    out["pol"] = "x" if p55["Gx"][0] > p55["Gy"][0] else "y"
    return out


def hpbw(theta, g):
    gd = 10 * np.log10(np.maximum(g, 1e-12)); im = int(np.argmax(gd)); lvl = gd[im] - 3
    l = r = None
    for i in range(im, 0, -1):
        if gd[i - 1] < lvl:
            l = theta[i - 1] + (lvl - gd[i - 1]) * (theta[i] - theta[i - 1]) / (gd[i] - gd[i - 1]); break
    for i in range(im, len(gd) - 1):
        if gd[i + 1] < lvl:
            r = theta[i] + (lvl - gd[i]) * (theta[i + 1] - theta[i]) / (gd[i + 1] - gd[i]); break
    return (r - l) if (l is not None and r is not None) else float("nan"), float(theta[im])


def summary(tag):
    o = load(tag)
    co = "Gx" if o["pol"] == "x" else "Gy"; cr = "Gy" if co == "Gx" else "Gx"
    eplane = 0 if o["pol"] == "x" else 90; hplane = 90 - eplane
    rows = []
    for fr in o["freqs"]:
        p = o["per"][fr]
        bwE, tE = hpbw(p["cuts"][eplane]["theta"], p["cuts"][eplane][co])
        bwH, tH = hpbw(p["cuts"][hplane]["theta"], p["cuts"][hplane][co])
        xpol = 10 * np.log10(p[cr][0] / p[co][0])
        fb = 10 * np.log10(p["G"][len(p["G"]) - 1] / p["G"][0]) if False else None
        rows.append(dict(f=fr, gmax=p["gmax"], gz=p["gz"], gieee_max=p["gmax"] - 10 * np.log10(p["mis"]), rad=p["rad"], tot=p["tot"],
                         bwE=bwE, bwH=bwH, tE=tE, tH=tH, xpol_bs=xpol, dirmax=p["dir_max"]))
    return o, rows


if __name__ == "__main__":
    o, rows = summary(sys.argv[1])
    print("поляризация:", o["pol"])
    for r in rows:
        print("%.1f  Gmax %.2f  Gz %.2f  G_IEEE %.2f  rad %.3f tot %.3f  ДН E %.0f H %.0f  (макс. E %.0f H %.0f)  кросс %.1f дБ  max@%s" % (
            r["f"], r["gmax"], r["gz"], r["gieee_max"], r["rad"], r["tot"], r["bwE"], r["bwH"], r["tE"], r["tH"], r["xpol_bs"], r["dirmax"]))
