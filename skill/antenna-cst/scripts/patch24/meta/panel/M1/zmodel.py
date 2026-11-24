# -*- coding: utf-8 -*-
"""Импеданс в модели связанных мод: подгонка Z у земли (без кабеля) патча b0 суммой двух параллельных RLC (моды u, v)
и последовательной цепи питания (R_f + j w L_f + 1/(j w C_f)); затем замена отклика моды u на отклик связанной пары
(патч u + мода МП), Z_u = R_u * g_u * (a/s). K_стU считается на порте 50 Ом через кабель 150 мм (обратно по deemb).
  zmodel.py fit                         -> параметры b0
  zmodel.py run f_bu k_u Q_bu z [k_v]   -> K_стU и КЭ варианта (знак связи -1)"""
import json
import sys

import numpy as np
from scipy.optimize import least_squares

sys.path.insert(0, r"C:\WORK\patch24\meta\panel\L_coupled")
sys.path.insert(0, r"C:\WORK\patch24\meta\panel\M1")
from deemb import load, deembed, ZC, EPS_PTFE, C0  # noqa: E402
from cmt4 import ke, band  # noqa: E402

OUT = r"C:\WORK\patch24\meta\panel\M1\zmodel_b0.json"


def zpatch(f, p):
    Rf, Lf, Cf, Ru, fu, qu, Rv, fv, qv = p
    w = 2 * np.pi * f
    z = Rf + 1j * w * Lf + 1 / (1j * w * Cf)
    z = z + Ru / (1 + 1j * qu * (f / fu - fu / f)) + Rv / (1 + 1j * qv * (f / fv - fv / f))
    return z


def to_port(f, za, L=150.0, zc=ZC):
    """Обратно к deembed: Z на порте по Z у земли (знак +1 как в deemb.deembed)."""
    t = np.tan(2 * np.pi * f * np.sqrt(EPS_PTFE) * L / C0)
    return zc * (za + 1j * zc * t) / (zc + 1j * za * t)


def kstu(z):
    g = np.abs((z - 50) / (z + 50))
    return (1 + g) / (1 - np.minimum(g, 0.999))


def fit_b0():
    d = load("b0")
    f, s = d["f"], d["s11"]
    za = deembed(f, s)
    sel = (f >= 2.15) & (f <= 2.75)
    ff, zz = f[sel], za[sel]
    p0 = [2.0, 1.0, 5.0, 70.0, 2.34, 13.0, 50.0, 2.52, 10.0]
    lb = [0, 0, 0.05, 5, 2.2, 3, 5, 2.35, 3]
    ub = [30, 20, 1e3, 300, 2.5, 40, 300, 2.7, 40]

    def res(p):
        r = (zpatch(ff, p) - zz) / 50
        return np.concatenate([r.real, r.imag])
    best = None
    for Lf0 in (0.3, 1.0, 3.0):
        for Cf0 in (1.0, 5.0, 50.0):
            p0[1], p0[2] = Lf0, Cf0
            r = least_squares(res, p0, bounds=(lb, ub))
            if best is None or r.cost < best.cost:
                best = r
    p = best.x
    zp = to_port(f, zpatch(f, p))
    k_model = kstu(zp)
    g = np.abs(s)
    k_cst = (1 + g) / (1 - np.minimum(g, 0.999))
    print("b0: R_f %.1f L_f %.3f нГн C_f %.2f пФ | u: R %.1f f %.3f Q %.1f | v: R %.1f f %.3f Q %.1f | невязка %.3f" % (
        p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8], np.sqrt(2 * best.cost / len(ff))))
    for q in np.arange(2.30, 2.651, 0.05):
        print("  %.2f K_CST %.2f K_модель %.2f" % (q, np.interp(q, f, k_cst), np.interp(q, f, k_model)))
    json.dump(dict(p=[float(x) for x in p]), open(OUT, "w"), indent=1)
    return p


def coupled_amp(f, fa, qa, fb, qb, k, z, sgn=-1.0):
    """g_a * a/s для пары (патч a, мода b): при k = z = 0 равно 1/(1 + j Q x)."""
    w = 2 * np.pi * f
    wa, wb = 2 * np.pi * fa, 2 * np.pi * fb
    ga, gb = wa / (2 * qa), wb / (2 * qb)
    kap = sgn * k * np.sqrt(wa * wb) / 2
    gab = z * np.sqrt(ga * gb)
    m11 = 1j * (w - wa) + ga
    m22 = 1j * (w - wb) + gb
    m12 = -1j * kap + gab
    det = m11 * m22 - m12 * m12
    return ga * m22 / det


def run(fbu, ku, qbu, z, kv=None, qbv=100.0, dfu=0.0, dfv=0.0, p=None, verbose=True):
    """Импеданс и КЭ при моде МП в канале u (петля вдоль u) и слабой моде v той же петли."""
    import cmt4
    p = json.load(open(OUT))["p"] if p is None else p
    Rf, Lf, Cf, Ru, fu, qu, Rv, fv, qv = p
    fu, fv = fu + dfu, fv + dfv
    kv = 0.15 * ku if kv is None else kv
    f = np.linspace(2.0, 2.9, 1801)
    w = 2 * np.pi * f
    zu = Ru * coupled_amp(f, fu, qu, fbu, qbu, ku, z)
    zv = Rv * coupled_amp(f, fv, qv, fbu, qbv, kv, z)
    za = Rf + 1j * w * Lf + 1 / (1j * w * Cf) + zu + zv
    K = kstu(to_port(f, za))
    # поле: те же моды с поправками частот (как в cmt4, но частоты и Q патча из rho-подгонки b0 со сдвигами)
    Eu = cmt4.channel(2.350 + dfu, 13.7, fbu, qbu, ku, z, -1.0)[0]
    Ev = 1.093 * cmt4.channel(2.538 + dfv, 9.8, fbu, qbv, kv, z, -1.0)[0]
    kk = ke(Ev / Eu)
    sel = (f >= 2.40 - 1e-9) & (f <= 2.50 + 1e-9)
    i45 = int(np.argmin(np.abs(f - 2.45)))
    ok = K <= 1.4
    lo = hi = i45
    if ok[i45]:
        while lo > 0 and ok[lo - 1]:
            lo -= 1
        while hi < len(f) - 1 and ok[hi + 1]:
            hi += 1
    out = dict(Kmax=float(K[sel].max()), K14=(float(f[lo]), float(f[hi])) if ok[i45] else None,
               KEmin=float(kk[sel].min()), KE07=band(f, kk),
               K_at=[float(np.interp(q, f, K)) for q in (2.35, 2.40, 2.45, 2.50, 2.55)])
    if verbose:
        print("f_bu %.3f k_u %.2f Q_bu %.1f z %.1f k_v %.3f df_u %+.0f df_v %+.0f | K_стU max(2,40-2,50) %.2f, K<=1,4 %s | "
              "K 2,35/2,40/2,45/2,50/2,55 %s | КЭmin %.2f, КЭ>=0,7 %s" % (
                  fbu, ku, qbu, z, kv, 1000 * dfu, 1000 * dfv, out["Kmax"],
                  "-" if out["K14"] is None else "%.3f-%.3f" % tuple(out["K14"]), "/".join("%.2f" % x for x in out["K_at"]),
                  out["KEmin"], "-" if out["KE07"] is None else "%.3f-%.3f" % out["KE07"]))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "fit":
        fit_b0()
    else:
        a = [float(x) for x in sys.argv[2:]]
        run(*a)
