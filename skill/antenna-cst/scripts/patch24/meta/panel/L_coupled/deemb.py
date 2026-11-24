# -*- coding: utf-8 -*-
"""Связанные резонаторы: снятие кабеля 150 мм (PTFE eps 2,1) с S11 и разбор поля на оси по диагоналям u, v.
  deemb.py tag1 tag2 ...   (только чтение runs/<tag>/data.npz)"""
import sys
import numpy as np

C0 = 299.792458  # мм*ГГц
EPS_PTFE = 2.1
ZC = 60 / np.sqrt(EPS_PTFE) * np.log(2.05 / 0.635)


def load(tag):
    return np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % tag)


def deembed(f, s, L=150.0, zc=ZC, sign=+1):
    """Импеданс у земли (z = 0) из S11 на порте z = -L."""
    zp = 50 * (1 + s) / (1 - s)
    t = np.tan(2 * np.pi * f * np.sqrt(EPS_PTFE) * L / C0)
    if sign < 0:
        t = -t
    return zc * (zp - 1j * zc * t) / (zc - 1j * zp * t)


def axis_uv(d):
    """E_u, E_v в зените на частотах дальнего поля (E_x = E_theta, E_y = E_phi при theta = 0, phi = 0)."""
    th, ph = d["theta"], d["phi"]
    i0 = int(np.argmin(np.abs(th) + np.abs(ph) / 1000))
    ex, ey = d["Et"][:, i0], d["Ep"][:, i0]
    eu, ev = (ex + ey) / np.sqrt(2), (ex - ey) / np.sqrt(2)
    return d["ff_freqs"], eu, ev


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        d = load(tag)
        f, s = d["f"], d["s11"]
        za = deembed(f, s)
        zb = deembed(f, s, sign=-1)
        g = np.abs(s)
        k = (1 + g) / (1 - np.minimum(g, 0.999))
        print("=" * 100)
        print(tag)
        qq = np.arange(2.0, 2.901, 0.05)
        print(" f     " + " ".join("%6.2f" % q for q in qq))
        print(" K     " + " ".join("%6.2f" % np.interp(q, f, k) for q in qq))
        print(" ReZa  " + " ".join("%6.1f" % np.interp(q, f, za.real) for q in qq))
        print(" ImZa  " + " ".join("%6.1f" % np.interp(q, f, za.imag) for q in qq))
        print(" ReZb  " + " ".join("%6.1f" % np.interp(q, f, zb.real) for q in qq))
        print(" ImZb  " + " ".join("%6.1f" % np.interp(q, f, zb.imag) for q in qq))
        # локальные максимумы Re Za
        rz = [(f[i], za.real[i], za.imag[i]) for i in range(1, len(f) - 1)
              if za.real[i] > za.real[i - 1] and za.real[i] >= za.real[i + 1]]
        print(" макс Re Za:", ", ".join("%.3f:%.0f%+.0fj" % m for m in rz))
        rzb = [(f[i], zb.real[i], zb.imag[i]) for i in range(1, len(f) - 1)
               if zb.real[i] > zb.real[i - 1] and zb.real[i] >= zb.real[i + 1]]
        print(" макс Re Zb:", ", ".join("%.3f:%.0f%+.0fj" % m for m in rzb))
        ff, eu, ev = axis_uv(d)
        rho = ev / eu
        print(" ff     " + " ".join("%7.3f" % q for q in ff))
        print(" |Eu|   " + " ".join("%7.2f" % abs(q) for q in eu))
        print(" |Ev|   " + " ".join("%7.2f" % abs(q) for q in ev))
        print(" argEu  " + " ".join("%7.0f" % np.degrees(np.angle(q)) for q in eu))
        print(" argEv  " + " ".join("%7.0f" % np.degrees(np.angle(q)) for q in ev))
        print(" |v/u|  " + " ".join("%7.2f" % abs(q) for q in rho))
        print(" arg v/u" + " ".join("%7.0f" % np.degrees(np.angle(q)) for q in rho))
        print(" КЭ     " + " ".join("%7.2f" % ((abs(r + 1j) - abs(r - 1j)) / (abs(r + 1j) + abs(r - 1j))) for r in rho))
