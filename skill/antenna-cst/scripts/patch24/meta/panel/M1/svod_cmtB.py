# -*- coding: utf-8 -*-
"""Сводящий: подгонка модели связанных мод (патч + мода петли в каждом канале u, v) к прогонам B_ по ВСЕМ данным сразу:
импеданс у земли (без кабеля 150 мм, плотная сетка), rho = Ev/Eu в зените (11 частот дальнего поля), КЭ зонда на оси.
Параметры по каналу c: f_b, Q_b, k, z (z может быть отрицательным), общий сдвиг мод патча df; знак связи s = -1 / +1.
Цепь питания и моды патча в импедансе из zmodel_b0.json (подгонка b0), моды в rho из подгонки rho b0 (2,350/13,7; 2,538/9,8).
Только чтение runs. Запуск: svod_cmtB.py тег1 тег2 ... -> svod_cmtB.json"""
import json
import os
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from deemb import deembed  # noqa: E402
from polan import axis_uv  # noqa: E402

R = r"C:\WORK\patch24\meta\runs\%s\data.npz"
OUT = r"C:\WORK\patch24\meta\panel\M1\svod_cmtB.json"
ZP = json.load(open(r"C:\WORK\patch24\meta\panel\M1\zmodel_b0.json"))["p"]
FA = {"u": (2.350, 13.7), "v": (2.538, 9.8)}
CV = 1.093


def amp(f, fa, qa, fb, qb, k, z, sgn):
    """(a, b) при возбуждении моды патча единичной волной; w в рад/нс."""
    w = 2 * np.pi * f
    wa, wb = 2 * np.pi * fa, 2 * np.pi * fb
    ga, gb = wa / (2 * qa), wb / (2 * qb)
    kap = sgn * k * np.sqrt(wa * wb) / 2
    gab = z * np.sqrt(ga * gb)
    m11 = 1j * (w - wa) + ga
    m22 = 1j * (w - wb) + gb
    m12 = -1j * kap + gab
    det = m11 * m22 - m12 * m12
    return m22 / det, -m12 / det, ga, gb


def field(f, fa, qa, fb, qb, k, z, sgn, psi=0.0):
    a, b, ga, gb = amp(f, fa, qa, fb, qb, k, z, sgn)
    return np.sqrt(ga) * a + np.sqrt(gb) * np.exp(1j * psi * f / 2.45) * b


def zin(f, x, sgn):
    fbu, qbu, ku, zu, fbv, qbv, kv, zv, df = x[:9]
    Rf, Lf, Cf, Ru, fu, qu, Rv, fv, qv = ZP
    w = 2 * np.pi * f
    au, _, gau, _ = amp(f, fu + df, qu, fbu, qbu, ku, zu, sgn)
    av, _, gav, _ = amp(f, fv + df, qv, fbv, qbv, kv, zv, sgn)
    return Rf + 1j * w * Lf + 1 / (1j * w * Cf) + Ru * gau * au + Rv * gav * av


def rho(f, x, sgn):
    fbu, qbu, ku, zu, fbv, qbv, kv, zv, df, psi = x
    Eu = field(f, FA["u"][0] + df, FA["u"][1], fbu, qbu, ku, zu, sgn, psi)
    Ev = CV * field(f, FA["v"][0] + df, FA["v"][1], fbv, qbv, kv, zv, sgn, psi)
    return Ev / Eu


def ke(r):
    q = np.abs(1 + 1j * r) / np.abs(1 - 1j * r)
    return (1 - q) / (1 + q)


def kstu_port(f, za):
    from zmodel import to_port, kstu  # noqa: E402
    return kstu(to_port(f, za))


def fit(tag, sgn, along):
    d = np.load(R % tag)
    f, s = d["f"], d["s11"]
    za = deembed(f, s)
    sz = (f >= 2.15) & (f <= 2.88)
    fz, zz = f[sz][::4], za[sz][::4]
    fq = d["ff_freqs"]
    Eu, Ev = axis_uv(d)
    rr = Ev / Eu
    fp, rp = d["probe_0_0_f"], d["probe_0_0_r"]
    sp = (fp >= 2.05) & (fp <= 2.90)
    fk, kk = fp[sp][::5], rp[sp][::5]

    def res(x):
        r1 = (zin(fz, x, sgn) - zz) / 50.0
        r2 = (rho(fq, x, sgn) - rr) / np.abs(rr)
        r3 = (ke(rho(fk, x, sgn)) - kk) * 0.7
        return np.concatenate([r1.real, r1.imag, r2.real * 1.5, r2.imag * 1.5, r3])
    lb = [2.2, 3.0, 0.0, -1.0, 2.2, 3.0, 0.0, -1.0, -0.06, -np.pi]
    ub = [3.2, 200.0, 0.5, 1.0, 3.2, 200.0, 0.5, 1.0, 0.06, np.pi]
    best = None
    strong, weak = (0, 4) if along == "u" else (4, 0)
    h = float(json.load(open(r"C:\WORK\patch24\meta\runs\%s\metrics.json" % tag, encoding="utf-8"))["params"]["gm"])
    for fb0, psi0 in [(a, b) for a in (2.55, 2.7, 2.85) for b in (2 * np.pi * (h + 4) / 122.4, 0.0)]:
        for k0 in (0.06, 0.15):
            for q0 in (6.0, 15.0):
                for z0 in (-0.5, 0.5):
                    x0 = [2.7, 50.0, 0.01, 0.0, 2.7, 50.0, 0.01, 0.0, 0.0, psi0]
                    x0[strong:strong + 4] = [fb0, q0, k0, z0]
                    x0[weak:weak + 4] = [fb0, 60.0, 0.01, 0.0]
                    try:
                        r = least_squares(res, np.clip(x0, lb, ub), bounds=(lb, ub), max_nfev=4000)
                    except Exception:
                        continue
                    if best is None or r.cost < best.cost:
                        best = r
    x = best.x
    ez = float(np.sqrt(np.mean(np.abs(zin(fz, x, sgn) - zz) ** 2)))
    er = float(np.max(np.abs(rho(fq, x, sgn) - rr) / np.abs(rr)))
    ek = float(np.sqrt(np.mean((ke(rho(fk, x, sgn)) - kk) ** 2)))
    return dict(x=[float(v) for v in x], cost=float(best.cost), ez=ez, er=er, ek=ek)


if __name__ == "__main__":
    out = json.load(open(OUT, encoding="utf-8")) if os.path.exists(OUT) else {}
    for t in sys.argv[1:]:
        P = json.load(open(r"C:\WORK\patch24\meta\runs\%s\metrics.json" % t, encoding="utf-8"))["params"]
        along = "u" if float(P["am"]) >= float(P.get("amy") or P["am"]) else "v"
        out[t] = dict(along=along)
        for sgn in (-1.0, 1.0):
            r = fit(t, sgn, along)
            out[t][str(int(sgn))] = r
            x = r["x"]
            print("%-16s петля вдоль %s, знак %+d: u: f_b %.3f Q_b %5.1f k %.3f z %+.2f | v: f_b %.3f Q_b %5.1f k %.3f z %+.2f | "
                  "df %+.0f МГц psi %+.0f° | невязка Z %.1f Ом, rho %.3f, КЭ %.3f" % (
                      t, along, sgn, x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], 1000 * x[8], np.degrees(x[9]), r["ez"], r["er"], r["ek"]))
        json.dump(out, open(OUT, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
