# -*- coding: utf-8 -*-
"""Метрики варианта: КНД/реализ. КУ (ко-пол., Людвиг-3, опорная y), УБЛ и ширина луча в φ = 0/45/90°, кросс-пол., активный КСВН.
  python metrics.py <name> [...]   (папки work\\<name>_out)"""
import json
import re
import sys

import numpy as np

W = r"C:\Users\koste\HFSS\reshetca2_review\work"
TH = np.arange(0, 181, 1.0)
PH = np.arange(0, 360, 3.0)


def cut_stats(x, g):
    k0 = int(np.argmax(g))
    g = g - g[k0]
    j = k0
    while j > 0 and g[j] > -3:
        j -= 1
    k = k0
    while k < len(g) - 1 and g[k] > -3:
        k += 1
    l_, r_ = j, k
    while l_ > 0 and g[l_ - 1] < g[l_]:
        l_ -= 1
    while r_ < len(g) - 1 and g[r_ + 1] < g[r_]:
        r_ += 1
    sel = np.zeros(len(g), bool)
    sel[:l_] = True
    sel[r_ + 1:] = True
    sel &= abs(x) <= 90
    return float(x[k] - x[j]), (float(g[sel].max()) if sel.any() else None)


def metrics(name):
    S = json.load(open("%s/%s_out/summary.json" % (W, name), encoding="utf-8"))
    eff = {}
    for it, d in S["s"].items():
        if isinstance(d, dict) and "Efficiencies" in it:
            key = "rad" if "Rad." in it else "tot"
            for x, y in zip(d["x"], d["y"]):
                eff.setdefault("%g" % x, {})[key] = complex(*y).real
    out = {"name": name, "ff": {}, "vswr": {}, "solver_s": S.get("solver_s")}
    lay = S["spec"]["layout"]
    xs, ys = [p[0] for p in lay], [p[1] for p in lay]
    rmax = max(R for R, _, _ in S["spec"]["elem"]["guide"]) + S["spec"]["elem"].get("wall", 0.25)
    rmax = max(rmax, max(d[1] for d in S["spec"]["elem"]["diel"]))
    out["footprint"] = (max(xs) - min(xs) + 2 * rmax, max(ys) - min(ys) + 2 * rmax)
    out["N"] = len(lay)
    for f, v in sorted(S["ff"].items(), key=lambda kv: float(kv[0])):
        a = np.loadtxt(v["file"])
        Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
        Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
        th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
        Eco = Et * np.sin(ph) + Ep * np.cos(ph)
        Ecr = Et * np.cos(ph) - Ep * np.sin(ph)
        U = abs(Et) ** 2 + abs(Ep) ** 2
        Prad = (U * np.sin(th)).sum() * np.radians(1.0) * np.radians(3.0)
        Dco = 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / Prad + 1e-30)
        Dcr = 10 * np.log10(4 * np.pi * abs(Ecr) ** 2 / Prad + 1e-30)
        e = eff.get("%g" % float(f), {"rad": np.nan, "tot": np.nan})
        r = {"Dco0": float(Dco[0, 0]), "eff_rad": e.get("rad", np.nan), "eff_tot": e.get("tot", np.nan),
             "RGco0": float(Dco[0, 0] + 10 * np.log10(e.get("tot", np.nan))),
             "XP": float(Dcr[TH <= 60].max() - Dco.max()), "cuts": {}}
        bk = Dco[TH >= 90].max() - Dco[0, 0]
        r["back"] = float(bk)
        for phc in (0, 45, 90):
            ip = int(round(phc / 3)) % len(PH)
            io = int(round((phc + 180) / 3)) % len(PH)
            x = np.r_[-TH[::-1][:-1], TH]
            y = np.r_[Dco[::-1, io][:-1], Dco[:, ip]]
            hp, sl = cut_stats(x, y)
            r["cuts"][phc] = {"x": x.tolist(), "co": y.tolist(), "cr": np.r_[Dcr[::-1, io][:-1], Dcr[:, ip]].tolist(), "hpbw": hp, "sll": sl}
        out["ff"][f] = r
    for it, d in S["s"].items():
        m = re.search(r"S-Parameters\\S(\d+),", it)
        if isinstance(d, dict) and m:
            x = np.array(d["x"])
            g = np.abs([complex(*z) for z in d["y"]])
            out["vswr"][int(m.group(1))] = {"f": x.tolist(), "v": ((1 + g) / (1 - np.minimum(g, 0.999))).tolist()}
    return out


def vs_stats(out, lo, hi):
    if not out["vswr"]:
        return None, None
    M = []
    for p, d in out["vswr"].items():
        f = np.array(d["f"])
        v = np.array(d["v"])
        M.append(v[(f >= lo) & (f <= hi)].max())
    return max(M), float(np.median(M))


def line(o):
    s = "%-24s N=%2d габарит %4.1f×%4.1f мм | " % (o["name"], o["N"], o["footprint"][0], o["footprint"][1])
    for f in ("32", "33.5", "35"):
        if f in o["ff"]:
            r = o["ff"][f]
            c = r["cuts"]
            s += "%s: КНД %.2f, КУ %.2f, УБЛ %.1f/%.1f/%.1f, 2θ %.0f° | " % (f, r["Dco0"], r["RGco0"], c[0]["sll"], c[45]["sll"], c[90]["sll"], c[0]["hpbw"])
    a, b = vs_stats(o, 33, 35)
    c_, d_ = vs_stats(o, 32, 35)
    s += "КСВН 33–35: худш. %.2f (мед. %.2f); 32–35: %.2f" % (a, b, c_) if a else ""
    return s


if __name__ == "__main__":
    res = {}
    for n in sys.argv[1:]:
        o = metrics(n)
        res[n] = o
        print(line(o))
    json.dump(res, open(W + "/metrics_last.json", "w"))


def beam2d(name, f):
    """Двумерная оценка луча: максимум, бассейн главного лепестка (заливка по убыванию), УБЛ вне его (θ ≤ 90°),
    ширина луча по −3 дБ в плоскости φ максимума."""
    S = json.load(open("%s/%s_out/summary.json" % (W, name), encoding="utf-8"))
    a = np.loadtxt(S["ff"][f]["file"])
    Et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
    Ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
    th, ph = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
    Eco = Et * np.sin(ph) + Ep * np.cos(ph)
    U = abs(Et) ** 2 + abs(Ep) ** 2
    Prad = (U * np.sin(th)).sum() * np.radians(1.0) * np.radians(3.0)
    D = 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / Prad + 1e-30)
    D[TH > 90, :] = np.minimum(D[TH > 90, :], D[TH > 90, :])
    from collections import deque
    up = TH <= 90
    Du = D[up]
    it, ip = np.unravel_index(np.argmax(Du), Du.shape)
    seen = np.zeros_like(Du, bool)
    seen[it, ip] = True
    q = deque([(it, ip)])
    nt, npp = Du.shape
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a_, b_ = i + di, (j + dj) % npp
            if a_ < 0:
                a_, b_ = 0, (j + npp // 2) % npp
            if a_ >= nt or seen[a_, b_]:
                continue
            if Du[a_, b_] <= Du[i, j] + 0.05:
                seen[a_, b_] = True
                q.append((a_, b_))
    if it == 0:
        seen[0, :] = True
    sll = float(Du[~seen].max() - Du[it, ip])
    io = np.unravel_index(np.argmax(np.where(seen, -99, Du)), Du.shape)
    # ширина луча в плоскости φ максимума
    p0 = PH[ip]
    x = np.r_[-TH[::-1][:-1], TH]
    ipo = int(round(((p0 + 180) % 360) / 3)) % len(PH)
    y = np.r_[D[::-1, ipo][:-1], D[:, ip]]
    k0 = int(np.argmax(y))
    j = k0
    while j > 0 and y[j] > y[k0] - 3:
        j -= 1
    k = k0
    while k < len(y) - 1 and y[k] > y[k0] - 3:
        k += 1
    return {"Dmax": float(Du[it, ip]), "th": float(TH[it]), "ph": float(p0), "sll": sll, "sll_at": (float(TH[io[0]]), float(PH[io[1]])),
            "hpbw": float(x[k] - x[j]), "D0": float(D[0, 0])}
