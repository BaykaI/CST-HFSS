# -*- coding: utf-8 -*-
"""Резонансы семейств u и v: подгонка поля на оси (нормированного на ток штыря) и отношения rho = E_v/E_u.
  modes.py tag1 tag2 ...      (только чтение runs/<tag>/data.npz)"""
import sys
import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
from deemb import load, deembed, axis_uv, ZC, EPS_PTFE, C0  # noqa: E402


def lor(f, fr, q):
    return 1.0 / (1 + 1j * q * (f / fr - fr / f))


def fit_rho(ff, rho):
    """rho = a e^{j phi} (1 + j x_u)/(1 + j x_v), одинаковая Q; параметры fu, fv, Q, a, phi."""
    def res(p):
        fu, fv, q, a, ph = p
        m = a * np.exp(1j * ph) * lor(ff, fv, q) / lor(ff, fu, q)
        r = (m - rho) / np.maximum(np.abs(rho), 0.3)
        return np.concatenate([r.real, r.imag])
    best = None
    for fu0 in (2.1, 2.25, 2.35):
        for dv in (0.1, 0.2, 0.3):
            for q0 in (6, 10, 15):
                p0 = [fu0, fu0 + dv, q0, 1.0, 0.0]
                try:
                    r = least_squares(res, p0, bounds=([1.6, 1.6, 1, 0.1, -1.5], [3.4, 3.6, 60, 10, 1.5]))
                except Exception:
                    continue
                if best is None or r.cost < best.cost:
                    best = r
    return best


def fit_T(ff, T, nmode=1):
    """T = sum A_i e^{j phi_i} lor(f, f_i, Q_i)."""
    def model(p):
        m = 0
        for i in range(nmode):
            a, ph, fr, q = p[4 * i: 4 * i + 4]
            m = m + a * np.exp(1j * ph) * lor(ff, fr, q)
        return m
    def res(p):
        r = (model(p) - T) / np.abs(T).max()
        return np.concatenate([r.real, r.imag])
    best = None
    A = np.abs(T).max()
    grid = [2.1, 2.2, 2.3, 2.4, 2.5, 2.6, 2.7] if nmode == 1 else [(2.2, 2.6), (2.3, 2.5), (2.1, 2.45), (2.35, 2.8)]
    for g in grid:
        for q0 in (5, 10, 20):
            for ph0 in (-2, 0, 2):
                if nmode == 1:
                    p0 = [A, ph0, g, q0]
                    lo, hi = [0, -10, 1.5, 0.5], [50 * A, 10, 4.0, 100]
                else:
                    p0 = [A, ph0, g[0], q0, A / 2, ph0, g[1], q0]
                    lo, hi = [0, -10, 1.5, 0.5] * 2, [50 * A, 10, 4.0, 100] * 2
                try:
                    r = least_squares(res, p0, bounds=(lo, hi))
                except Exception:
                    continue
                if best is None or r.cost < best.cost:
                    best = r
    return best, model(best.x)


def analyse(tag, verbose=True):
    d = load(tag)
    f, s = d["f"], d["s11"]
    za = deembed(f, s)
    ga = (za - ZC) / (za + ZC)
    ff, eu, ev = axis_uv(d)
    # ток штыря у земли на частотах дальнего поля (с точностью до константы): I ~ e^{-j beta L} (1 - Gamma_a)
    beta_l = 2 * np.pi * ff * np.sqrt(EPS_PTFE) * 150.0 / C0
    gaf = np.interp(ff, f, ga.real) + 1j * np.interp(ff, f, ga.imag)
    cur = np.exp(-1j * beta_l) * (1 - gaf)
    tu, tv = eu / cur, ev / cur
    out = dict(tag=tag)
    r = fit_rho(ff, ev / eu)
    fu, fv, q, a, ph = r.x
    out["rho"] = dict(fu=fu, fv=fv, Q=q, a=a, ph=np.degrees(ph), split=fv - fu, qs=q * (fv - fu) / np.sqrt(fu * fv),
                      cost=r.cost)
    bu, mu = fit_T(ff, tu)
    bv, mv = fit_T(ff, tv)
    out["Tu"] = dict(f=bu.x[2], Q=bu.x[3], A=bu.x[0], cost=bu.cost)
    out["Tv"] = dict(f=bv.x[2], Q=bv.x[3], A=bv.x[0], cost=bv.cost)
    # прямые оценки: максимум |T|
    out["Tu_abs"] = np.abs(tu)
    out["Tv_abs"] = np.abs(tv)
    out["Tu_ph"] = np.degrees(np.unwrap(np.angle(tu)))
    out["Tv_ph"] = np.degrees(np.unwrap(np.angle(tv)))
    out["ff"] = ff
    # полная направленность в зените (RHCP+LHCP) и излучательный КПД
    grz, tot = d["grz"], d["tot"]
    s11f = np.interp(ff, f, np.abs(s))
    out["D_tot"] = 10 * np.log10(grz / tot)
    out["eta_rad"] = tot / (1 - s11f ** 2)
    if verbose:
        o = out
        print("%-16s rho-подгонка: f_u %.3f  f_v %.3f  раснос %.0f МГц  Q %.1f  Q*d/f %.2f  |a| %.2f  ф %+.0f  (ошибка %.3f)"
              % (tag, o["rho"]["fu"], o["rho"]["fv"], 1000 * o["rho"]["split"], o["rho"]["Q"], o["rho"]["qs"],
                 o["rho"]["a"], o["rho"]["ph"], o["rho"]["cost"]))
        print("   T_u: f %.3f Q %.1f (ошибка %.3f) | T_v: f %.3f Q %.1f (ошибка %.3f)"
              % (o["Tu"]["f"], o["Tu"]["Q"], o["Tu"]["cost"], o["Tv"]["f"], o["Tv"]["Q"], o["Tv"]["cost"]))
        print("   ff     " + " ".join("%6.3f" % q for q in ff))
        print("   |Tu|   " + " ".join("%6.2f" % q for q in o["Tu_abs"] / max(o["Tu_abs"].max(), o["Tv_abs"].max())))
        print("   |Tv|   " + " ".join("%6.2f" % q for q in o["Tv_abs"] / max(o["Tu_abs"].max(), o["Tv_abs"].max())))
        print("   фTu    " + " ".join("%6.0f" % q for q in o["Tu_ph"]))
        print("   фTv    " + " ".join("%6.0f" % q for q in o["Tv_ph"]))
        print("   D_tot  " + " ".join("%6.2f" % q for q in o["D_tot"]))
        print("   КПДизл " + " ".join("%6.2f" % q for q in o["eta_rad"]))
    return out


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        analyse(tag)
