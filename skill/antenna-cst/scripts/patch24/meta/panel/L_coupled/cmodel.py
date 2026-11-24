# -*- coding: utf-8 -*-
"""Игрушечная модель: пара мод патча (u, v) + согласованная пара мод МП (f_mu = s*f_pu, f_mv = s*f_pv),
связь K2 = k^2 Q_p Q_m, излучение МП eta (доля поля моды МП в зените относительно патча).
Поле семейства F: E_F ~ V_F (1 - j*eta/(1 + j x_mF)), V_F = 1/(1 + j x_pF + K2/(1 + j x_mF)).
Печатает центр КП, максимум КЭ на оси, полосу КЭ>=0,7 и K_стU-подобную ширину по |V|."""
import numpy as np
fpu, fpv, Qp = 2.357, 2.549, 11.5
f = np.linspace(2.2, 2.75, 5501)


def xq(f, f0, q):
    return q * (f / f0 - f0 / f)


def run(s, Qm, k, eta, dm=1.0):
    K2 = k * k * Qp * Qm
    out = {}
    E = {}
    for F, fp in (("u", fpu), ("v", fpv)):
        fm = s * fp * (dm if F == "v" else 1.0)
        xm = xq(f, fm, Qm)
        V = 1 / (1 + 1j * xq(f, fp, Qp) + K2 / (1 + 1j * xm))
        E[F] = V * (1 - 1j * eta / (1 + 1j * xm))
    rho = 1.07 * E["v"] / E["u"]
    ke = (abs(rho + 1j) - abs(rho - 1j)) / (abs(rho + 1j) + abs(rho - 1j))
    i = int(np.argmax(ke))
    ok = ke >= 0.7
    if ok[i]:
        lo = hi = i
        while lo > 0 and ok[lo - 1]:
            lo -= 1
        while hi < len(f) - 1 and ok[hi + 1]:
            hi += 1
        band = (f[lo], f[hi])
    else:
        band = None
    return f[i], ke[i], band


print("s = f_m/f_p, Q_m, k, eta | центр КП (макс КЭ) | макс КЭ | полоса КЭ>=0,7")
for s in (1.10, 1.05, 1.0, 0.95):
    for k in (0.06, 0.10, 0.13):
        for eta in (0.0, 1.5, -1.5):
            fc, km, b = run(s, 5.0, k, eta)
            print("s %.2f Q_m 5 k %.2f eta %+.1f | %.3f | %.2f | %s" % (
                s, k, eta, fc, km, "-" if b is None else "%.3f-%.3f (%d МГц)" % (b[0], b[1], round(1000 * (b[1] - b[0])))))
fc, km, b = run(1.0, 5.0, 0.0, 0.0)
print("без МП: центр %.3f КЭ %.2f полоса %s" % (fc, km, b))
