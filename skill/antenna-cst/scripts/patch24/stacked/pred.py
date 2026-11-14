# -*- coding: utf-8 -*-
"""Прогноз круговой поляризации по расчёту ЛП-этажерки (квадратные патчи, зонд на оси x).

Срез углов расщепляет диагональные моды u (ниже) и v (выше) на долю delta. Каждая мода -
копия ЛП-отклика, сдвинутая по частоте: H_u(f) = H(f/(1-d/2)), H_v(f) = H(f/(1+d/2)); зонд на оси x
возбуждает обе поровну. В зените E_R = [a(1+j) + b(1-j)]/2, E_L = [a(1-j) + b(1+j)]/2 (a = H_u, b = H_v),
вход Z = [Z(f/ku) + Z(f/kv)]/2. Общий масштаб sigma - сдвиг всей конструкции по частоте.
  pred.py <файл.npz> [...]"""
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\patch24\stacked")
import core


def predict(d, delta, sigma, band=(2.4, 2.5), n=41):
    f = d["f"]
    fp = d["fp"]
    H = d["pEt"][0]                      # зенит, E_theta при phi=0 = E_x
    Z = core.ZC * (1 + d["s11"]) / (1 - d["s11"])
    fb = np.linspace(band[0], band[1], n)
    ku, kv = 1 - delta / 2, 1 + delta / 2
    hi = lambda x: np.interp(x, fp, H.real) + 1j * np.interp(x, fp, H.imag)
    zi = lambda x: np.interp(x, f, Z.real) + 1j * np.interp(x, f, Z.imag)
    a = hi(sigma * fb / ku)
    b = hi(sigma * fb / kv)
    ER = (a * (1 + 1j) + b * (1 - 1j)) / 2
    EL = (a * (1 - 1j) + b * (1 + 1j)) / 2
    r = (abs(ER) - abs(EL)) / (abs(ER) + abs(EL))
    z = (zi(sigma * fb / ku) + zi(sigma * fb / kv)) / 2
    g = abs((z - core.ZC) / (z + core.ZC))
    return fb, r, (1 + g) / (1 - g), z


def predict_cone(d, delta, sigma=1.0):
    """Эллиптичность по конусу theta <= 45 для частот мониторов: E = a E_u + b E_v,
    E_u - ЛП-диаграмма, повёрнутая на +45 град (мода вдоль (1,1)), E_v - на -45 град."""
    th, ph = d["theta"], d["phi"]
    sh = int(round(45 / (ph[1] - ph[0])))
    fp, H = d["fp"], d["pEt"][0]
    hi = lambda x: np.interp(x, fp, H.real) + 1j * np.interp(x, fp, H.imag)
    ku, kv = 1 - delta / 2, 1 + delta / 2
    out = []
    for i, fq in enumerate(d["freqs"]):
        Et, Ep = d["Et"][i], d["Ep"][i]
        h0 = hi(sigma * fq)
        a = hi(sigma * fq / ku) / h0
        b = hi(sigma * fq / kv) / h0
        Etc = a * np.roll(Et, sh, axis=1) + b * np.roll(Et, -sh, axis=1)
        Epc = a * np.roll(Ep, sh, axis=1) + b * np.roll(Ep, -sh, axis=1)
        ER, EL = core.cp_parts(Etc, Epc)
        r = (abs(ER) - abs(EL)) / (abs(ER) + abs(EL))
        out.append((float(r[0].mean()), float(r[th <= 45].min())))
    return out


if __name__ == "__main__":
    for fn in sys.argv[1:]:
        d = np.load(fn)
        best = None
        for sigma in np.arange(0.90, 1.101, 0.005):
            for delta in np.arange(0.01, 0.121, 0.0025):
                fb, r, vs, z = predict(d, delta, sigma)
                c = max((vs.max() - 1) / 0.4, (1 - r.min()) / 0.4)
                if best is None or c < best[0]:
                    best = (c, sigma, delta, r.min(), vs.max())
        c, sigma, delta, rmin, vmax = best
        # ЛП: резонансы и КСВН
        s = d["s11"]
        f = d["f"]
        db = 20 * np.log10(abs(s))
        mins = [k for k in range(1, len(f) - 1) if db[k] < db[k - 1] and db[k] <= db[k + 1] and db[k] < -3]
        print("%s: лучший прогноз sigma %.3f delta %.4f -> r0_min %.2f VSWR_max %.2f | ЛП минимумы %s" % (
            fn, sigma, delta, rmin, vmax, ", ".join("%.3f(%.0f)" % (f[k], db[k]) for k in mins)))
        # чувствительность: r0_min / VSWR при sigma лучшем для нескольких delta
        print("    delta:", " ".join("%.3f:%.2f/%.2f" % ((dl,) + (lambda q: (q[1].min(), q[2].max()))(predict(d, dl, sigma)))
                                     for dl in (0.02, 0.03, 0.04, 0.05, 0.06, 0.08)))
        if "pEt" in d and abs(sigma - 1) < 0.03:
            pc = predict_cone(d, delta, sigma)
            print("    конус (зенит/мин по theta<=45) при delta %.4f:" % delta,
                  " ".join("%.2f/%.2f" % x for x in pc))
