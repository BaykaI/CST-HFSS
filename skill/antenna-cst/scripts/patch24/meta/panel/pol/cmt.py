# -*- coding: utf-8 -*-
"""Модель связанных мод: в каждом канале (u, v) мода патча (параметры из b0) + мода МП (fm, Gm, kappa, beta).
H_c(f) = [1 - beta*kappa/(f - fm - j Gm)] / [f - fp - j Gp - kappa^2/(f - fm - j Gm)],   rho = C * H_v / H_u.
Подгонка по комплексному rho на 9 частотах дальнего поля + КЭ на оси по зонду (2,05-2,90).
  cmt.py tag [sym|split]    sym: одна мода МП на оба канала; split: свои fm_u, fm_v (остальное общее)."""
import sys
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\pol")
from polan import axis_uv, ke_from_rho, fit_rho, model  # noqa: E402

R = r"C:\WORK\patch24\meta\runs\%s\data.npz"


def H(f, fp, gp, fm, gm, ka, be):
    dm = f - fm - 1j * gm          # e^{+jwt}: полюс f0 + jG
    return (1 - be * ka / dm) / (f - fp - 1j * gp - ka ** 2 / dm)


def patch_b0():
    d = np.load(R % "b0")
    Eu, Ev = axis_uv(d)
    b = fit_rho(d["ff_freqs"], Ev / Eu)
    a, ph, fu, qu, fv, qv = b.x
    # перевод Q -> полуширина G = f/(2Q)
    return dict(C=a * np.exp(1j * ph), fu=fu, gu=fu / (2 * qu), fv=fv, gv=fv / (2 * qv))


def rho_model(f, P, q):
    # q: [fmu, fmv, gm, ka_u, ka_v, |be|, arg be, dfu, dfv]
    fmu, fmv, gm, kau, kav, bm, ba, dfu, dfv = q
    be = bm * np.exp(1j * ba)
    Hu = H(f, P["fu"] + dfu, P["gu"], fmu, gm, kau, be)
    Hv = H(f, P["fv"] + dfv, P["gv"], fmv, gm, kav, be)
    return P["C"] * (P["gv"] / P["gu"]) * Hv / Hu     # нормировка лоренцианов на пик


def fit(tag, mode):
    d = np.load(R % tag)
    P = patch_b0()
    fq = d["ff_freqs"]
    Eu, Ev = axis_uv(d)
    rho = Ev / Eu
    fp, rp = d["probe_0_0_f"], d["probe_0_0_r"]
    sel = (fp >= 2.05) & (fp <= 2.90)
    fk, kk = fp[sel][::9], rp[sel][::9]

    def unpack(x):
        if mode == "sym":
            fm, gm, ka, bm, ba = x
            return [fm, fm, gm, ka, ka, bm, ba, 0.0, 0.0]
        if mode == "split":
            fmu, fmv, gm, ka, bm, ba = x
            return [fmu, fmv, gm, ka, ka, bm, ba, 0.0, 0.0]
        if mode == "static":       # без моды МП: только статические сдвиги мод патча
            dfu, dfv = x
            return [9.0, 9.0, 0.1, 0.0, 0.0, 0.0, 0.0, dfu, dfv]

    def res(x):
        q = unpack(x)
        r1 = (rho_model(fq, P, q) - rho) / np.abs(rho)
        r2 = (ke_from_rho(rho_model(fk, P, q)) - kk) * 0.5
        return np.concatenate([r1.real, r1.imag, r2])

    best = None
    if mode == "sym":
        starts = [[fm, gm, ka, bm, ba] for fm in (2.5, 2.7, 2.9, 3.1, 3.4) for gm in (0.1, 0.3) for ka in (0.1, 0.25)
                  for bm in (0.0, 1.0) for ba in (0.0, 3.0)]
        lb, ub = [2.0, 0.01, 0.0, 0.0, -np.pi], [4.5, 1.5, 0.8, 10, np.pi]
    elif mode == "split":
        starts = [[fm, fm + dd, gm, ka, bm, ba] for fm in (2.6, 2.8, 3.0, 3.2) for dd in (-0.1, 0.0, 0.1)
                  for gm in (0.1, 0.3) for ka in (0.15, 0.3) for bm in (0.0, 1.0) for ba in (0.0,)]
        lb, ub = [2.0, 2.0, 0.01, 0.0, 0.0, -np.pi], [4.5, 4.5, 1.5, 0.8, 10, np.pi]
    else:
        starts = [[-0.1, -0.15]]
        lb, ub = [-0.5, -0.5], [0.3, 0.3]
    for s in starts:
        try:
            r = least_squares(res, s, bounds=(lb, ub))
        except Exception:
            continue
        if best is None or r.cost < best.cost:
            best = r
    q = unpack(best.x)
    rr = res(best.x)
    n = len(fq)
    e_rho = np.sqrt(np.mean(rr[:2 * n] ** 2))
    e_ke = np.sqrt(np.mean((rr[2 * n:] / 0.5) ** 2))
    print("%-16s %-6s fm_u %.3f fm_v %.3f  Gm %.3f (Qm %.1f)  kappa %.3f  beta %.2f/%+.0f  dfu %+.3f dfv %+.3f | ошибка rho %.3f, КЭ %.3f" % (
        tag, mode, q[0], q[1], q[2], q[0] / (2 * q[2]), q[3], q[5], np.degrees(q[6]), q[7], q[8], e_rho, e_ke))
    return q, P


if __name__ == "__main__":
    tags = sys.argv[1:]
    for tag in tags:
        for mode in ("static", "sym", "split"):
            fit(tag, mode)
