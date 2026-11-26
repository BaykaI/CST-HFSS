# -*- coding: utf-8 -*-
"""Модель связанных резонаторов для патча с кольцом (приставка KA_).
Две диагональные моды патча i = 1 (d1 = (1,1), нижняя), 2 (d2 = (1,-1), верхняя), включены последовательно во вход:
  Z_in = jX(f) + R1/D1 + R2/D2,   D_i = 1 + jQ_i*d(f, f_i) + K_i / (1 + jQr_i*d(f, fr_i)),   d(f, f0) = f/f0 - f0/f
K_i = k_i^2 Q_i Qr_i - связь моды патча i с модой кольца той же поляризации (fr_i, Qr_i).
S11 = exp(-j*2*pi*f*tau - a) * (Z_in - 50)/(Z_in + 50)  (кабель 150 мм).
Поле в зените: E_i ~ (1 - G) * sqrt(R_i) / D_i * (1 + B_i / (1 + jQr_i*d(f, fr_i))), B_i комплексное (излучение кольца
относительно патча с учётом высоты).  Отношение E2/E1 сравнивается с расчётом (uv_diag)."""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

RUNS = Path(r"C:\WORK\patch24\meta\runs")
Z0 = 50.0


def load(tag):
    z = np.load(RUNS / tag / "data.npz", allow_pickle=True)
    th, ph = z["theta"], z["phi"]
    i = np.where(th == 0)[0]
    j = i[np.argmin(np.abs(ph[i]))]
    p0 = np.deg2rad(ph[j])
    Et, Ep = z["Et"][:, j], z["Ep"][:, j]
    Ex = Et * np.cos(p0) - Ep * np.sin(p0)
    Ey = Et * np.sin(p0) + Ep * np.cos(p0)
    E1, E2 = (Ex + Ey) / np.sqrt(2), (Ex - Ey) / np.sqrt(2)
    m = json.load(open(RUNS / tag / "metrics.json", encoding="utf-8"))
    return dict(tag=tag, f=z["f"], s=z["s11"], ff=z["ff_freqs"].astype(float), E1=E1, E2=E2,
                fa=z["probe_0_0_f"], ax=z["probe_0_0_r"], m=m)


def dlt(f, f0):
    return f / f0 - f0 / f


# порядок параметров
NAMES = ["tau", "a", "X0", "X1", "f1", "f2", "Q1", "Q2", "R1", "R2",
         "K1", "K2", "K1i", "K2i", "fr1", "fr2", "Qr1", "Qr2", "Bre", "Bim", "B2re", "B2im"]


def unpack(x, fix):
    """fix: словарь имя -> значение (фиксированные) либо имя -> ("=", другое имя) для связи."""
    p = {}
    it = iter(x)
    for n in NAMES:
        if n in fix and not isinstance(fix[n], tuple):
            p[n] = fix[n]
        elif n in fix:
            p[n] = None
        else:
            p[n] = next(it)
    for n in NAMES:
        if p[n] is None:
            p[n] = p[fix[n][1]]
    return p


def Dmod(p, f):
    g1 = 1.0 / (1 + 1j * p["Qr1"] * dlt(f, p["fr1"]))
    g2 = 1.0 / (1 + 1j * p["Qr2"] * dlt(f, p["fr2"]))
    D1 = 1 + 1j * p["Q1"] * dlt(f, p["f1"]) + (p["K1"] + 1j * p["K1i"]) * g1
    D2 = 1 + 1j * p["Q2"] * dlt(f, p["f2"]) + (p["K2"] + 1j * p["K2i"]) * g2
    return D1, D2, g1, g2


def zin(p, f):
    D1, D2, _, _ = Dmod(p, f)
    return 1j * (p["X0"] + p["X1"] * (f - 2.45)) + p["R1"] / D1 + p["R2"] / D2


def s11(p, f, cable=True):
    Z = zin(p, f)
    G = (Z - Z0) / (Z + Z0)
    if cable:
        G = G * np.exp(-2j * np.pi * f * p["tau"] - p["a"])
    return G


def fields(p, f):
    D1, D2, g1, g2 = Dmod(p, f)
    G = s11(p, f, cable=False)
    B1 = p["Bre"] + 1j * p["Bim"]
    B2 = p["B2re"] + 1j * p["B2im"]
    E1 = (1 - G) * np.sqrt(p["R1"]) / D1 * (1 + B1 * g1)
    E2 = (1 - G) * np.sqrt(p["R2"]) / D2 * (1 + B2 * g2)
    return E1, E2


def ke_of(E1, E2):
    """КЭ со знаком (+ правая) по диагональным составляющим, как в uv_diag: Ex = (E1+E2)/sqrt2, Ey = (E1-E2)/sqrt2."""
    Ex, Ey = (E1 + E2) / np.sqrt(2), (E1 - E2) / np.sqrt(2)
    ER, EL = (Ex + 1j * Ey) / np.sqrt(2), (Ex - 1j * Ey) / np.sqrt(2)
    a, b = np.abs(ER), np.abs(EL)
    return (a - b) / (a + b)


def vswr(G):
    g = np.minimum(np.abs(G), 0.999)
    return (1 + g) / (1 - g)


def band(x, ok, fc=2.45):
    i0 = int(np.argmin(np.abs(x - fc)))
    if not ok[i0]:
        return 0.0, None
    lo = hi = i0
    while lo > 0 and ok[lo - 1]:
        lo -= 1
    while hi < len(x) - 1 and ok[hi + 1]:
        hi += 1
    return float(x[hi] - x[lo]), (float(x[lo]), float(x[hi]))


def CF(f):
    """Коэффициент поля в зените (по голому патчу b0): |E_расч| = CF * |E_мод|."""
    return 1.752 * (1 + 0.19 * (f - 2.45))


def fit(d, x0, fix, sgn, frange=(2.2, 2.8), wE=3.0, bounds=None, verbose=0, wA=1.0):
    sel = (d["f"] >= frange[0]) & (d["f"] <= frange[1])
    f, s = d["f"][sel][::4], d["s"][sel][::4]
    ff = d["ff"]
    Rm = d["E2"] / d["E1"]
    free = [n for n in NAMES if n not in fix]
    x = np.array([x0[n] for n in free], float)
    lo = np.array([(bounds or {}).get(n, DEFB[n])[0] for n in free], float)
    hi = np.array([(bounds or {}).get(n, DEFB[n])[1] for n in free], float)
    x = np.clip(x, lo + 1e-9, hi - 1e-9)

    def res(x):
        p = unpack(x, fix)
        r = s11(p, f) - s
        E1, E2 = fields(p, ff)
        rr = sgn * E2 / E1
        # отношение мод: логарифм амплитуды и фаза
        e = np.log(rr / Rm)
        w = wE / np.sqrt(len(ff)) * np.sqrt(len(f)) * 0.1
        a1 = np.log(np.abs(E1) * CF(ff) / np.abs(d["E1"]))
        a2 = np.log(np.abs(E2) * CF(ff) / np.abs(d["E2"]))
        return np.concatenate([r.real, r.imag, w * e.real, w * e.imag, wA * w * a1, wA * w * a2])
    o = least_squares(res, x, bounds=(lo, hi), x_scale=np.maximum(np.abs(x), 0.05), max_nfev=4000)
    p = unpack(o.x, fix)
    G = s11(p, d["f"][sel])
    es = float(np.sqrt(np.mean(np.abs(G - d["s"][sel]) ** 2)))
    E1, E2 = fields(p, ff)
    rr = sgn * E2 / E1
    eph = np.degrees(np.angle(rr / Rm))
    eam = np.abs(rr) / np.abs(Rm)
    return p, dict(rms_s=es, dph=eph, dam=eam, cost=o.cost)


DEFB = dict(tau=(0.5, 4.0), a=(0.0, 0.3), X0=(-100, 150), X1=(-300, 400), f1=(2.2, 2.6), f2=(2.3, 2.7),
            Q1=(3, 60), Q2=(3, 60), R1=(5, 400), R2=(5, 400), K1=(-20, 20), K2=(-20, 20), K1i=(-20, 20), K2i=(-20, 20), fr1=(2.3, 3.2), fr2=(2.3, 3.2),
            Qr1=(1.5, 80), Qr2=(1.5, 80), Bre=(-10, 10), Bim=(-10, 10), B2re=(-10, 10), B2im=(-10, 10))

NORING = dict(K1=0.0, K2=0.0, K1i=0.0, K2i=0.0, fr1=2.7, fr2=2.7, Qr1=10.0, Qr2=10.0, Bre=0.0, Bim=0.0, B2re=0.0, B2im=0.0)
SYMRING = dict(K2=("=", "K1"), K2i=("=", "K1i"), fr2=("=", "fr1"), Qr2=("=", "Qr1"), B2re=("=", "Bre"), B2im=("=", "Bim"))


def report(d, p, info, sgn):
    f = d["f"]
    G = s11(p, f)
    k = vswr(G)
    km = vswr(d["s"])
    ff = d["ff"]
    E1, E2 = fields(p, ff)
    rr = sgn * E2 / E1
    Rm = d["E2"] / d["E1"]
    print("%s: СКО s11 %.4f" % (d["tag"], info["rms_s"]))
    print("   " + " ".join("%s=%.4g" % (n, p[n]) for n in NAMES))
    print("   f       " + " ".join("%6.0f" % (q * 1e3) for q in ff))
    print("   K расч. " + " ".join("%6.2f" % v for v in np.interp(ff, f, km)))
    print("   K мод.  " + " ".join("%6.2f" % v for v in np.interp(ff, f, k)))
    print("   |d2/d1| " + " ".join("%6.2f" % v for v in np.abs(Rm)) + "  расч.")
    print("           " + " ".join("%6.2f" % v for v in np.abs(rr)) + "  мод.")
    print("   |E1| дБ " + " ".join("%6.1f" % v for v in 20 * np.log10(np.abs(d["E1"]))) + "  расч.")
    print("           " + " ".join("%6.1f" % v for v in 20 * np.log10(np.abs(E1) * CF(ff))) + "  мод.")
    print("   |E2| дБ " + " ".join("%6.1f" % v for v in 20 * np.log10(np.abs(d["E2"]))) + "  расч.")
    print("           " + " ".join("%6.1f" % v for v in 20 * np.log10(np.abs(E2) * CF(ff))) + "  мод.")
    print("   фаза    " + " ".join("%6.0f" % v for v in np.degrees(np.angle(Rm))) + "  расч.")
    print("           " + " ".join("%6.0f" % v for v in np.degrees(np.angle(rr))) + "  мод.")
