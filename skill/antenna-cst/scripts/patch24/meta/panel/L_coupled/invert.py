# -*- coding: utf-8 -*-
"""Обратная задача двух связанных резонаторов по частотам мод u, v (из подгонки rho = E_v/E_u):
  патч f_pu, f_pv (b0) + мода МП f_m (одна для u и v) со связью k  ->  наблюдаемые нижние моды f_u', f_v'.
  Для анизотропных МП: k берётся от симметричного близнеца, f_mu и f_mv находятся по отдельности."""
import sys
import numpy as np
from scipy.optimize import brentq, least_squares

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
from modes import analyse  # noqa: E402


def eig2(fp, fm, k):
    a, b = fp ** 2, fm ** 2
    m = (a + b) / 2
    d = np.sqrt(((b - a) / 2) ** 2 + k ** 2 * a * b)
    return np.sqrt(m - d), np.sqrt(m + d)


def solve_sym(fpu, fpv, fu1, fv1):
    def res(p):
        fm, k = p
        return [eig2(fpu, fm, k)[0] - fu1, eig2(fpv, fm, k)[0] - fv1]
    best = None
    for fm0 in (2.6, 2.8, 3.0, 3.5):
        for k0 in (0.05, 0.15, 0.3):
            r = least_squares(res, [fm0, k0], bounds=([fpv + 0.01, 0.0], [8.0, 0.9]))
            if best is None or r.cost < best.cost:
                best = r
    return best.x, best.cost


def solve_fm(fp, f1, k):
    """f_m (выше f_p) по нижней моде f1 при известной k."""
    g = lambda fm: eig2(fp, fm, k)[0] - f1
    try:
        return brentq(g, fp + 1e-3, 10.0)
    except ValueError:
        return float("nan")


if __name__ == "__main__":
    tags = sys.argv[1:]
    b = analyse("b0", verbose=False)["rho"]
    fpu, fpv = b["fu"], b["fv"]
    print("b0: f_pu %.3f f_pv %.3f Q %.1f" % (fpu, fpv, b["Q"]))
    res = {}
    for t in tags:
        r = analyse(t, verbose=False)["rho"]
        (fm, k), c = solve_sym(fpu, fpv, r["fu"], r["fv"])
        up_u, up_v = eig2(fpu, fm, k)[1], eig2(fpv, fm, k)[1]
        res[t] = (r, fm, k)
        print("%-16s f_u' %.3f f_v' %.3f (сдвиг %+.0f / %+.0f МГц, раснос %.0f) | симм.: f_m %.3f k %.3f (ост %.1e) -> верхние u %.3f v %.3f"
              % (t, r["fu"], r["fv"], 1000 * (r["fu"] - fpu), 1000 * (r["fv"] - fpv), 1000 * (r["fv"] - r["fu"]),
                 fm, k, c, up_u, up_v))
    # анизотропные: k как у симметричного близнеца
    twins = {"a1_p14_g6_cm3": "m3_g6", "a3_p14_g6_cm3x": "m3_g6", "c1_p14_g6_cc1": "m3_g6", "c2_p14_g6_cc2": "m3_g6",
             "a2_p14_g6_cm5": "m3_g6", "c3_N3_g3_cc1": "s2_N3_g3", "a5_p11_g6_cm3": "s2_p11_g6",
             "a4_p11_g3_cm3": "s2_p11_g3"}
    for t, tw in twins.items():
        if t in res and tw in res:
            r = res[t][0]
            k = res[tw][2]
            fmu = solve_fm(fpu, r["fu"], k)
            fmv = solve_fm(fpv, r["fv"], k)
            print("%-16s при k %.3f (как %s): f_mu %.3f f_mv %.3f  -> раснос МП %+.0f МГц (%.1f %%)"
                  % (t, k, tw, fmu, fmv, 1000 * (fmv - fmu), 100 * (fmv - fmu) / np.sqrt(fmu * fmv)))
