# -*- coding: utf-8 -*-
"""Разбор расчётов ветки S1 и цепные оценки по Z(f).
  python s1ana.py rep тег [тег ...]              - строка журнала, Z в точках, пики R, резонансы, ДН
  python s1ana.py dC тегA тегB                   - разность двух расчётов как последовательная ёмкость: D = jw(Z_A - Z_B)
                                                    (1/C_A - 1/C_B в 1/пФ по частотам B8 и B3)
  python s1ana.py lin тегA тегB t [dC_пФ]         - линейная смесь Z = Z_A + t (Z_B - Z_A) и добавочная посл. ёмкость
"""
import math
import sys

import numpy as np

sys.path.insert(0, r"C:\WORK\cube_ant")
sys.path.insert(0, r"C:\WORK\cube_ant\panel\R3")
import cubelib as L  # noqa: E402

B8, B3 = (0.880, 0.960), (1.710, 1.880)
FG = np.round(np.concatenate([np.arange(0.70, 1.16, 0.002), np.arange(1.40, 2.10, 0.002)]), 4)


def kv(Z):
    g = np.abs((Z - 50) / (Z + 50))
    return (1 + g) / (1 - np.minimum(g, 0.9999))


def zg(tag, fg=FG):
    f, Z, Q, K = L.zq(tag)
    return np.interp(fg, f, Z.real) + 1j * np.interp(fg, f, Z.imag)


def bands_k(Z, f=FG):
    out = {}
    for nm, (a, b) in (("B8", B8), ("B3", B3)):
        s = (f >= a - 1e-9) & (f <= b + 1e-9)
        k = kv(Z[s])
        w = (f >= a - 0.2) & (f <= b + 0.2)
        kk = kv(Z)
        i = int(np.argmin(np.where(w, kk, np.inf)))
        out[nm] = dict(kmax=float(k.max()), e1=float(k[0]), e2=float(k[-1]), fmin=float(f[i]), kmin=float(kk[i]))
    return out


def fmt(b):
    return "B8 %.2f (%.2f/%.2f, мин %.2f на %.3f) | B3 %.2f (%.2f/%.2f, мин %.2f на %.3f)" % (
        b["B8"]["kmax"], b["B8"]["e1"], b["B8"]["e2"], b["B8"]["kmin"], b["B8"]["fmin"],
        b["B3"]["kmax"], b["B3"]["e1"], b["B3"]["e2"], b["B3"]["kmin"], b["B3"]["fmin"])


def zs(C_pF, f):
    return 1.0 / (1j * 2 * np.pi * f * 1e9 * C_pF * 1e-12)


def rep(tag):
    m = L.load(tag)
    print("=" * 110)
    if m is None or "error" in m:
        print(tag, m)
        return
    print(L.line(m))
    print("  ", m["params"].get("desc", ""))
    f, Z, Q, K = L.zq(tag)
    pts = (0.80, 0.88, 0.92, 0.96, 1.05, 1.30, 1.45, 1.55, 1.65, 1.71, 1.75, 1.795, 1.84, 1.88, 1.95, 2.05)
    print("   Z:", "  ".join("%.3f %s" % (fr, "%.0f%+.0fj" % (np.interp(fr, f, Z.real), np.interp(fr, f, Z.imag)))
                           for fr in pts))
    print("   пики R:", m.get("Rpk"))
    print("   резонансы:", m.get("res"))
    try:
        import dn
        for c in dn.crit(tag):
            print("   %.3f ГГц: максимум %+5.1f° (КНД %.1f дБи), КНД у горизонта %.1f (мин %.1f) дБи, нер. %.1f дБ,"
                  " зенит ниже макс. %.0f дБ, E_th %.3f, КПД %.0f/%.0f %%" % (
                      c["f"], c["el"], c["dmax"], c["dh"], c["dhmin"], c["rip_h"], c["zen"], c["vp"],
                      100 * c["rad"], 100 * c["tot"]))
    except Exception as e:
        print("   ДН:", repr(e)[:200])


def dC(ta, tb):
    za, zb = zg(ta), zg(tb)
    w = 2 * np.pi * FG * 1e9
    D = 1j * w * (za - zb) * 1e-12       # 1/пФ
    for nm, (a, b) in (("B8", B8), ("B3", B3)):
        s = (FG >= a - 0.05) & (FG <= b + 0.05)
        print("  %s: D = 1/C_A - 1/C_B [1/пФ]: %s" % (nm, " ".join("%.3f:%.3f%+.3fj" % (fr, d.real, d.imag)
                                                                   for fr, d in zip(FG[s][::10], D[s][::10]))))


def lin(ta, tb, t, dc=None):
    za, zb = zg(ta), zg(tb)
    Z = za + t * (zb - za)
    if dc:
        Z = Z + zs(dc, FG) * 1.0
    print("  t %.2f, доб. C %s: %s" % (t, dc, fmt(bands_k(Z))))
    return Z


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "rep":
        for t in sys.argv[2:]:
            rep(t)
    elif cmd == "dC":
        dC(sys.argv[2], sys.argv[3])
    elif cmd == "lin":
        lin(sys.argv[2], sys.argv[3], float(sys.argv[4]), float(sys.argv[5]) if len(sys.argv) > 5 else None)
