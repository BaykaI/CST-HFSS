# -*- coding: utf-8 -*-
"""Основа - подогнанные моды реального варианта (fu, Qu, fv, Qv, C); добавляем резонанс МП в канале v (fm_v, k_v) и,
по желанию, в канале u (fm_u, k_u); общие Qm, beta. Ограничения k <= 0,15, Qm 5..25, |beta| <= 1."""
import sys
import numpy as np
from scipy.optimize import differential_evolution
from polan import ke_from_rho, axis_uv, fit_rho
from cmt import H

f = np.linspace(2.25, 2.65, 801)


def base(tag):
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
    Eu, Ev = axis_uv(d)
    a, ph, fu, qu, fv, qv = fit_rho(d["ff_freqs"], Ev / Eu).x
    return dict(C=a * np.exp(1j * ph), fu=fu, gu=fu / (2 * qu), fv=fv, gv=fv / (2 * qv))


def rho(P, fmu, fmv, qm, ku, kv, be):
    Hu = H(f, P["fu"], P["gu"], fmu, fmu / (2 * qm), ku, be)
    Hv = H(f, P["fv"], P["gv"], fmv, fmv / (2 * qm), kv, be)
    return P["C"] * (P["gv"] / P["gu"]) * Hv / Hu


def worst(ke, a, b):
    s = (f >= a) & (f <= b)
    return ke[s].min()


def _main():
  for tag in sys.argv[1:]:
    P = base(tag)
    for mode in ("v", "uv"):
        for tgt in ((2.40, 2.50), (2.35, 2.55)):
            if mode == "v":
                bounds = [(2.3, 3.2), (5, 25), (0, 0.15), (-1, 1)]
                fn = lambda x: rho(P, 9.0, x[0], x[1], 0.0, x[2], x[3])
            else:
                bounds = [(2.3, 3.2), (2.3, 3.2), (5, 25), (0, 0.15), (0, 0.15), (-1, 1)]
                fn = lambda x: rho(P, x[0], x[1], x[2], x[3], x[4], x[5])
            r = differential_evolution(lambda x: -worst(ke_from_rho(fn(x)), *tgt), bounds, seed=13, maxiter=250, popsize=40,
                                       tol=1e-9, polish=False)
            ke = ke_from_rho(fn(r.x))
            print("%-14s %-2s цель %-12s: %s | худший КЭ 2,40-2,50 %.2f, 2,35-2,55 %.2f" % (
                tag, mode, str(tgt), " ".join("%.3f" % v for v in r.x), worst(ke, 2.40, 2.50), worst(ke, 2.35, 2.55)))
