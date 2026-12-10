# -*- coding: utf-8 -*-
"""Доводка FZ_: модель отклика по двум ёмкостям от опорного расчёта FD.
Z(r_jr, r_i) = Z_опоры + [M(jw C_j(r_jr)) - M(jw C_j опоры)] + 1/(jw) (1/C_s(r_i) - 1/C_s опоры),
M - дробно-линейная модель по трём расчётам FD с разным кольцом перемычки (F1_tc_jm, F1_c2, F1_tc_jp, на каждой
частоте точно), C_j по электростатике (estat.py) при меди 18 мкм, C_s = C_f + C_ш (axcap.py) при меди 18 мкм.
  python -B fz_an.py look ИМЯ [ИМЯ ...]         K_стU, края, минимумы, резонансы расчётов FD
  python -B fz_an.py opt ОПОРА [rjr0 ri0]        поиск r_jr, r_i по модели от опорного расчёта"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant\panel\F1")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\S1")
import fdlib as F  # noqa: E402

OUT = Path(r"C:\WORK\cube_ant\fdretune")
FG = F.FG
W = 2 * np.pi * FG * 1e9
B8, B3 = F.B8, F.B3


def cj(r_jr, tcu):
    import estat
    return estat.cj(r_p=0.4, r_a=r_jr, r_b=r_jr + 0.3, h=0.01, tcu=tcu, z_h=14.514 - tcu, t=0.764)


def cs(r_i, tcu):
    import axcap
    lv = dict(gnd=0.0, hb=13.75, h_hat=14.514, b3=19.601, hd=20.365, tcu=tcu, zport=tcu + 0.5)
    d = axcap.cf_feed(r_i, r_d=28.28, lv=lv, h=0.02)
    return d["Cf"] + d["Ch"]


class Tab:
    """Таблицы C_j(r_jr) и C_s(r_i) при меди 18 мкм (кэш fz_tab.json)."""
    def __init__(self, tcu=0.018):
        p = OUT / ("fz_tab_%d.json" % round(tcu * 1000))
        if p.exists():
            T = json.load(open(p, encoding="utf-8"))
        else:
            RJ = list(np.round(np.arange(1.70, 2.101, 0.05), 3))
            RI = list(np.round(np.arange(4.9, 6.21, 0.1), 3))
            T = dict(RJ=RJ, CJ=[cj(r, tcu) for r in RJ], RI=RI, CS=[cs(r, tcu) for r in RI])
            p.write_text(json.dumps(T, indent=1), encoding="utf-8")
        self.T = T

    def cj(self, r):
        return float(np.interp(r, self.T["RJ"], self.T["CJ"]))

    def cs(self, r):
        return float(np.interp(r, self.T["RI"], self.T["CS"]))

    def rjr(self, c):
        return float(np.interp(c, self.T["CJ"], self.T["RJ"]))


def mobius_cj():
    """M(y) по F1_tc_jm, F1_c2, F1_tc_jp (кольцо 1,785 / 1,815 / 1,845, медь 35 мкм)."""
    T35 = Tab(0.035)
    names = [("F1_tc_jm_fd", 1.785), ("F1_c2_fd", 1.815), ("F1_tc_jp_fd", 1.845)]
    ys = [1j * W * T35.cj(r) * 1e-12 for _, r in names]
    Zs = [F.zg(n) for n, _ in names]
    return F.mobius_fit(ys, Zs), T35


def resonances(Z):
    r, pk = F.res_list(Z)
    return r, pk


def look(names):
    for n in names:
        Z = F.zg(n)
        b = F.bands(Z)
        r, pk = resonances(Z)
        print("%s: %s" % (n, F.fmt(b)))
        print("   X=0: %s" % ", ".join("%.4f %s R%.0f" % (f, t, R) for f, R, t in r))
        print("   пики R: %s" % ", ".join("%.4f R%.0f" % (f, R) for f, R in pk))
        for f0 in (0.88, 0.92, 0.96, 1.71, 1.795, 1.88):
            i = int(np.argmin(np.abs(FG - f0)))
            print("   Z(%.3f) = %.1f %+.1fj" % (f0, Z[i].real, Z[i].imag), end="")
        print()


def score(Z, margin=True):
    """Наибольший K_стU в полосах + штраф за минимумы вне полос и полосу без минимума."""
    k = F.kv(Z)
    pen = 0.0
    kmax = 0.0
    for a, b in (B8, B3):
        s = (FG >= a - 1e-9) & (FG <= b + 1e-9)
        kmax = max(kmax, float(k[s].max()))
        w = np.where((FG > a - 0.12) & (FG < b + 0.12))[0]
        mins = [i for i in w[1:-1] if k[i] < k[i - 1] and k[i] <= k[i + 1] and k[i] < 1.6]
        inside = [i for i in mins if a <= FG[i] <= b]
        out = [i for i in mins if not (a <= FG[i] <= b)]
        if not inside:
            pen += 0.3
        for i in out:
            d = min(abs(FG[i] - a), abs(FG[i] - b))
            pen += 0.1 + 2.0 * d
    return kmax + pen, kmax


def predict(Zref, coef, Tq, rjr0, ri0, rjr, ri):
    y0 = 1j * W * Tq.cj(rjr0) * 1e-12
    y1 = 1j * W * Tq.cj(rjr) * 1e-12
    Z = Zref + F.mobius_eval(coef, y1) - F.mobius_eval(coef, y0)
    D = 1.0 / Tq.cs(ri) - 1.0 / Tq.cs(ri0)
    return Z + F.zser(D)


def opt(ref, rjr0=1.815, ri0=5.367):
    coef, T35 = mobius_cj()
    Tq = Tab(0.018)
    Zref = F.zg(ref)
    print("опора %s: %s" % (ref, F.fmt(F.bands(Zref))))
    print("C_j(%.3f) медь 18 мкм %.4f пФ, C_s(%.3f) %.4f пФ" % (rjr0, Tq.cj(rjr0), ri0, Tq.cs(ri0)))
    best = []
    for rjr in np.arange(1.76, 1.98, 0.0025):
        for ri in np.arange(5.0, 6.0, 0.01):
            Z = predict(Zref, coef, Tq, rjr0, ri0, rjr, ri)
            sc, km = score(Z)
            best.append((sc, km, round(float(rjr), 4), round(float(ri), 3)))
    best.sort()
    for sc, km, rjr, ri in best[:12]:
        Z = predict(Zref, coef, Tq, rjr0, ri0, rjr, ri)
        print("r_jr %.4f (C_j %+.2f %%) r_i %.3f (C_s %+.2f %%): оценка %.3f, %s" % (
            rjr, 100 * (Tq.cj(rjr) / Tq.cj(rjr0) - 1), ri, 100 * (Tq.cs(ri) / Tq.cs(ri0) - 1), sc,
            F.fmt(F.bands(Z))))
    # сечения: только кольцо, только островок
    print("только кольцо (r_i %.3f):" % ri0)
    for rjr in (1.80, 1.815, 1.83, 1.84, 1.85, 1.86, 1.87, 1.88, 1.90):
        Z = predict(Zref, coef, Tq, rjr0, ri0, rjr, ri0)
        print("  r_jr %.3f: %s" % (rjr, F.fmt(F.bands(Z))))
    print("только островок (r_jr %.3f):" % rjr0)
    for ri in (5.2, 5.3, 5.367, 5.43, 5.5, 5.6, 5.7):
        Z = predict(Zref, coef, Tq, rjr0, ri0, rjr0, ri)
        print("  r_i %.3f: %s" % (ri, F.fmt(F.bands(Z))))
    return best[:12]


if __name__ == "__main__":
    if sys.argv[1] == "look":
        look(sys.argv[2:])
    elif sys.argv[1] == "opt":
        a = [float(x) for x in sys.argv[3:5]]
        opt(sys.argv[2], *a)
    elif sys.argv[1] == "tab":
        print(Tab(0.018).T)
        print(Tab(0.035).T)
