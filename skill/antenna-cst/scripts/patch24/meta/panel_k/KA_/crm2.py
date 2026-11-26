# -*- coding: utf-8 -*-
"""Расширение crm: второй резонатор на моде 1 (петля вдоль d1 над кольцом): параметры Kb, Kbi, frb, Qrb, Bbre, Bbim.
D1 = 1 + jQ1 d1 + K1 g1 + Kb gb;  E1 ~ (1 + B1 g1 + Bb gb)/D1."""
import sys, json
import numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KA_")
import crm

EXTRA = ["Kb", "Kbi", "frb", "Qrb", "Bbre", "Bbim"]


def parts(p, f):
    g1 = 1.0 / (1 + 1j * p["Qr1"] * crm.dlt(f, p["fr1"]))
    g2 = 1.0 / (1 + 1j * p["Qr2"] * crm.dlt(f, p["fr2"]))
    gb = 1.0 / (1 + 1j * p.get("Qrb", 5.0) * crm.dlt(f, p.get("frb", 2.6)))
    Kb = p.get("Kb", 0.0) + 1j * p.get("Kbi", 0.0)
    D1 = 1 + 1j * p["Q1"] * crm.dlt(f, p["f1"]) + (p["K1"] + 1j * p["K1i"]) * g1 + Kb * gb
    D2 = 1 + 1j * p["Q2"] * crm.dlt(f, p["f2"]) + (p["K2"] + 1j * p["K2i"]) * g2
    return D1, D2, g1, g2, gb


def s11(p, f, cable=True):
    D1, D2, _, _, _ = parts(p, f)
    Z = 1j * (p["X0"] + p["X1"] * (f - 2.45)) + p["R1"] / D1 + p["R2"] / D2
    G = (Z - 50.0) / (Z + 50.0)
    if cable:
        G = G * np.exp(-2j * np.pi * f * p["tau"] - p["a"])
    return G


def fields(p, f):
    D1, D2, g1, g2, gb = parts(p, f)
    G = s11(p, f, cable=False)
    E1 = (1 - G) * np.sqrt(p["R1"]) / D1 * (1 + (p["Bre"] + 1j * p["Bim"]) * g1 + (p.get("Bbre", 0.0) + 1j * p.get("Bbim", 0.0)) * gb)
    E2 = (1 - G) * np.sqrt(p["R2"]) / D2 * (1 + (p["B2re"] + 1j * p["B2im"]) * g2)
    return E1, E2


def summ(p, label, f=np.linspace(2.0, 2.9, 901), quiet=False):
    k = crm.vswr(s11(p, f))
    E1, E2 = fields(p, f)
    ke = crm.ke_of(E1, E2)
    w14, b14 = crm.band(f, k <= 1.4)
    w20, b20 = crm.band(f, k <= 2.0)
    wE, bE = crm.band(f, ke >= 0.7)
    sel = (f >= 2.4) & (f <= 2.5)
    ffq = np.array([2.35, 2.40, 2.45, 2.50, 2.55, 2.60])
    r = E2 / E1
    if not quiet:
        print("%-40s K14 %s %3.0f K2 %3.0f Kmax %.2f | КЭ245 %.2f полоса %s %3.0f | фаза %s | КЭ %s" % (
            label, ("%.3f-%.3f" % b14) if b14 else "      -      ", w14 * 1e3, w20 * 1e3, k[sel].max(), np.interp(2.45, f, ke),
            ("%.3f-%.3f" % bE) if bE else "      -      ", wE * 1e3,
            " ".join("%3.0f" % v for v in np.degrees(np.angle(np.interp(ffq, f, r)))),
            " ".join("%.2f" % v for v in np.interp(ffq, f, ke))))
    return dict(w14=w14, w20=w20, kmax=float(k[sel].max()), ke=float(np.interp(2.45, f, ke)), wE=wE, b14=b14, bE=bE)


def fit(d, x0, free, frange=(2.2, 2.8), bounds=None):
    """free: имена свободных параметров (остальные из x0)."""
    sel = (d["f"] >= frange[0]) & (d["f"] <= frange[1])
    f, s = d["f"][sel][::4], d["s"][sel][::4]
    ff = d["ff"]
    Rm = d["E2"] / d["E1"]
    B = dict(crm.DEFB, Kb=(-20, 20), Kbi=(-20, 20), frb=(2.3, 3.3), Qrb=(3, 40), Bbre=(-4, 4), Bbim=(-4, 4))
    B.update(bounds or {})
    lo = np.array([B[n][0] for n in free], float); hi = np.array([B[n][1] for n in free], float)
    x = np.clip(np.array([x0[n] for n in free], float), lo + 1e-9, hi - 1e-9)

    def res(x):
        p = dict(x0); p.update(zip(free, x))
        r = s11(p, f) - s
        E1, E2 = fields(p, ff)
        e = np.log(E2 / E1 / Rm)
        w = 3.0 / np.sqrt(len(ff)) * np.sqrt(len(f)) * 0.1
        a1 = np.log(np.abs(E1) * crm.CF(ff) / np.abs(d["E1"])); a2 = np.log(np.abs(E2) * crm.CF(ff) / np.abs(d["E2"]))
        return np.concatenate([r.real, r.imag, w * e.real, w * e.imag, w * a1, w * a2])
    o = least_squares(res, x, bounds=(lo, hi), x_scale=np.maximum(np.abs(x), 0.05), max_nfev=3000)
    p = dict(x0); p.update(zip(free, o.x))
    G = s11(p, d["f"][sel])
    E1, E2 = fields(p, ff)
    return p, dict(rms_s=float(np.sqrt(np.mean(np.abs(G - d["s"][sel]) ** 2))), dph=np.degrees(np.angle(E2 / E1 / Rm)), cost=o.cost)
