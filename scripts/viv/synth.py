# -*- coding: utf-8 -*-
"""Синтез возбуждения по встроенным диаграммам элементов: поправки фаз δ_n (фазовращатели, без потерь)
и ослаблений att_n ≥ 0 (аттенюаторы) к номинальному лучу - минимум худшего УБЛ одновременно на 13.5/14.25/15 ГГц
(одна настройка на всю полосу). Поправка фазы на частоте f: δ_n·(f/F0)^1.1 (ФВ почти ЛЗ).
Цель: мягкий максимум УБЛ (log-sum-exp) + штраф потери усиления. Аналитический градиент, L-BFGS.
  synth.py [att=0|1] [<ключи sysmodel2>]"""
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize

os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
USE_ATT = "att=1" in sys.argv[1:]
_extra = os.environ.get("SYS_KEYS", "").split()          # доп. ключи sysmodel2 (напр. qc)
sys.argv = [sys.argv[0]] + ([a for a in sys.argv[1:] if not a.startswith("att=") and a not in _extra] or
                            _extra + ["cpl4", "noatt", "ttd", "tbits=4", "dline=1", "comp=ideal", "hyb=4"])
sys.path.insert(0, r"C:\WORK\viv")
import sysmodel2 as sm

DU = 0.312
BETA = 1.5                     # 1/дБ: мягкость максимума
PAT = {1: (sm.Et, sm.Ep, sm.cal)}
PAT.update(sm.EDGE)


def setup(b):
    m, ma, uu, vv, t = sm.steer(*b)
    F = []
    for k in range(3):
        aA = sm.network(m, ma, sm.Q["sum"], k)[0]
        e1, e2, cc = PAT[k]
        G = cc * (abs(aA @ e1) ** 2 + abs(aA @ e2) ** 2)
        i = int(np.argmax(G))
        mask = ~((abs(sm.u - sm.u[i]) < DU) & (abs(sm.v - sm.v[i]) < DU))
        # только точки видимой полусферы вне главного лепестка
        A1 = aA[:, None] * e1[:, mask]
        A2 = aA[:, None] * e2[:, mask]
        P1 = aA * e1[:, i]
        P2 = aA * e2[:, i]
        F.append(dict(A1=A1, A2=A2, P1=P1, P2=P2, s=(sm.FR[k] / sm.F0) ** 1.1, G0=G[i] / cc, aA=aA, k=k))
    return F, (m, ma)


def obj(x, F, lam=3.0):
    n = 64
    d = x[:n]
    att = x[n:] ** 2 if USE_ATT else np.zeros(n)
    amp = 10 ** (-att / 20)
    J, g = 0.0, np.zeros_like(x)
    C = 10 / math.log(10)
    for f in F:
        w = amp * np.exp(1j * d * f["s"])
        E1 = w @ f["A1"]
        E2 = w @ f["A2"]
        G = abs(E1) ** 2 + abs(E2) ** 2
        p1 = w @ f["P1"]
        p2 = w @ f["P2"]
        Gp = abs(p1) ** 2 + abs(p2) ** 2
        r = C * np.log(G / Gp)
        mx = r.max()
        e = np.exp(BETA * (r - mx))
        Z = e.sum()
        J += mx + math.log(Z) / BETA
        q = e / Z                                           # dJ/dr
        # dG/dw (комплексное): для параметра θ с dw/dθ = w·c -> dG = 2 Re(conj(E)·(A·(w c)))
        # δ: c = j s ; att: c = -ln10/20 · 2x
        dGd1 = 2 * np.real(np.conj(E1)[None, :] * (1j * f["s"] * w[:, None] * f["A1"]) +
                           np.conj(E2)[None, :] * (1j * f["s"] * w[:, None] * f["A2"]))
        dGpd = 2 * np.real(np.conj(p1) * (1j * f["s"] * w * f["P1"]) + np.conj(p2) * (1j * f["s"] * w * f["P2"]))
        g[:n] += C * ((dGd1 / G[None, :]) @ q - dGpd / Gp)
        # потеря усиления в пике (штраф) относительно номинала
        J -= lam * C * math.log(Gp / f["G0"]) / 3
        g[:n] -= lam * C * dGpd / Gp / 3
        if USE_ATT:
            ca = -math.log(10) / 20 * 2 * x[n:]
            dGa = 2 * np.real(np.conj(E1)[None, :] * (w[:, None] * f["A1"]) + np.conj(E2)[None, :] * (w[:, None] * f["A2"])) * ca[:, None]
            dGpa = 2 * np.real(np.conj(p1) * w * f["P1"] + np.conj(p2) * w * f["P2"]) * ca
            g[n:] += C * ((dGa / G[None, :]) @ q - dGpa / Gp) - lam * C * dGpa / Gp / 3
    return J, g


def evalx(x, F):
    out = []
    att = x[64:] ** 2 if USE_ATT else np.zeros(64)
    for f in F:
        w = 10 ** (-att / 20) * np.exp(1j * x[:64] * f["s"])
        G = abs(w @ f["A1"]) ** 2 + abs(w @ f["A2"]) ** 2
        Gp = abs(w @ f["P1"]) ** 2 + abs(w @ f["P2"]) ** 2
        out.append((10 * np.log10(G.max() / Gp), 10 * np.log10(Gp / f["G0"])))
    return out


if __name__ == "__main__":
    res = {}
    NIT = int(os.environ.get("SYN_IT", "1"))            # итерации через полную сетевую модель (только фазы)
    RANGE_USE = float(os.environ.get("SYN_RANGE", "9"))  # доля диапазона ФВ, доступная лучу (9 - без ограничения)
    for b in ((0, 0), (30, 0), (30, 90), (30, 45)):
        acc = np.zeros(64)
        sm.EXTRA.clear()
        for it in range(NIT):
            F, st = setup(b)                            # реальное возбуждение с учётом накопленных поправок
            x0 = np.zeros(128 if USE_ATT else 64)
            if USE_ATT:
                x0[64:] = 0.05
            # ограничение диапазона ФВ: опережение + δ в [0, RANGE_USE·диапазон - кванты ЛЗ]  (запас на нагрев)
            advn = np.array([float(sm._advF[1](mi)) for mi in st[0]])
            top = RANGE_USE * sm.ADV_MAX - math.radians(float(os.environ.get("SYN_QRES", "0")))
            bnd = [(-acc[i], max(top - advn[i] - acc[i], -acc[i])) for i in range(64)]
            if USE_ATT:
                bnd += [(None, None)] * 64
            r = minimize(obj, x0, args=(F,), jac=True, method="L-BFGS-B", bounds=bnd if RANGE_USE < 1.5 else None,
                         options=dict(maxiter=500))
            if it == 0:
                e0 = evalx(x0 * 0, F)
            acc = acc + r.x[:64]
            sm.EXTRA[b] = np.exp(1j * acc)
            if NIT > 1:
                print("   итерация %d: %s" % (it, " ".join("%5.1f" % a for a, _ in evalx(r.x, F))), flush=True)
        e1 = evalx(r.x, F)
        res[b] = np.r_[acc, r.x[64:]]
        sm.EXTRA.clear()
        print("луч %-8s УБЛ было %s -> стало %s дБ | ΔG %s дБ | δ σ %.1f° макс %.1f°%s" % (
            b, " ".join("%5.1f" % a for a, _ in e0), " ".join("%5.1f" % a for a, _ in e1),
            " ".join("%+.2f" % g for _, g in e1), np.degrees(np.std(r.x[:64])), np.degrees(abs(r.x[:64]).max()),
            (" | ослабл. макс %.1f дБ" % (r.x[64:] ** 2).max()) if USE_ATT else ""), flush=True)
    np.savez(r"C:\WORK\viv\work\synth_%s%s.npz" % ("att" if USE_ATT else "ph", os.environ.get("SYNTH_TAG", "")),
             **{"%d_%d" % b: x for b, x in res.items()})
