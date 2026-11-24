# -*- coding: utf-8 -*-
"""Знак beta*kappa по реальным вариантам: подгонка с модой МП выше полосы (2,9..4,5 ГГц) при beta > 0 и beta < 0."""
import sys
import numpy as np
from scipy.optimize import least_squares
from polan import axis_uv, ke_from_rho
from cmt import rho_model, patch_b0

P = patch_b0()
for tag in sys.argv[1:]:
    d = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)
    fq = d["ff_freqs"]; Eu, Ev = axis_uv(d); rho = Ev / Eu
    fp, rp = d["probe_0_0_f"], d["probe_0_0_r"]; sel = (fp >= 2.05) & (fp <= 2.90); fk, kk = fp[sel][::9], rp[sel][::9]
    out = []
    for sgn in (+1, -1):
        best = None
        for fmu in (3.0, 3.5, 4.2):
            for fmv in (3.0, 3.5, 4.2):
                for ka in (0.2, 0.4):
                    for bm in (0.3, 1.5):
                        x0 = [fmu, fmv, 0.2, ka, bm]
                        def res(x):
                            q = [x[0], x[1], x[2], x[3], x[3], sgn * x[4], 0.0, 0.0, 0.0]
                            r1 = (rho_model(fq, P, q) - rho) / np.abs(rho)
                            r2 = (ke_from_rho(rho_model(fk, P, q)) - kk) * 0.5
                            return np.concatenate([r1.real, r1.imag, r2])
                        try:
                            r = least_squares(res, x0, bounds=([2.9, 2.9, 0.02, 0.0, 0.0], [4.5, 4.5, 1.0, 0.7, 4.0]))
                        except Exception:
                            continue
                        if best is None or r.cost < best.cost:
                            best = r
        n = len(fq)
        e = np.sqrt(np.mean(best.fun[:2 * n] ** 2))
        out.append("beta%s: fm_u %.2f fm_v %.2f k %.2f |beta| %.2f ошибка %.3f" % ("+" if sgn > 0 else "-", best.x[0], best.x[1], best.x[3], best.x[4], e))
    print("%-15s %s" % (tag, " || ".join(out)))
