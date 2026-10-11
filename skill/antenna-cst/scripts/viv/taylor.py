# -*- coding: utf-8 -*-
"""Веса Тейлора для N-элементной решётки и проверка множителя решётки.

taylor(N, sll_db, nbar) -> амплитуды (макс = 1) для элементов с шагом d,
взятые выборкой непрерывного распределения Тейлора по апертуре длиной N*d."""
import math


def taylor(N, sll_db, nbar):
    R = 10 ** (sll_db / 20)
    A = math.acosh(R) / math.pi
    s2 = nbar ** 2 / (A ** 2 + (nbar - 0.5) ** 2)
    F = {}
    for m in range(1, nbar):
        num = 1.0
        for n in range(1, nbar):
            num *= 1 - m ** 2 / (s2 * (A ** 2 + (n - 0.5) ** 2))
        den = 1.0
        for n in range(1, nbar):
            if n != m:
                den *= 1 - m ** 2 / n ** 2
        F[m] = (-1) ** (m + 1) * num / (2 * den)
    w = []
    for k in range(N):
        p = (k - (N - 1) / 2) / N                 # положение в долях апертуры
        w.append(1 + 2 * sum(F[m] * math.cos(2 * math.pi * m * p) for m in F))
    mx = max(w)
    return [x / mx for x in w]


def af_stats(w, d_lam, th0=0.0):
    """Множитель решётки: УБЛ, ширина -3 дБ, КИП (эффективность распределения)."""
    N = len(w)
    s0 = math.sin(math.radians(th0))
    pts = []
    for i in range(-900, 901):
        th = i / 10
        u = math.sin(math.radians(th)) - s0
        re = sum(w[k] * math.cos(2 * math.pi * d_lam * k * u) for k in range(N))
        im = sum(w[k] * math.sin(2 * math.pi * d_lam * k * u) for k in range(N))
        pts.append((th, 20 * math.log10(max(math.hypot(re, im), 1e-9))))
    pk = max(pts, key=lambda p: p[1])
    ip = pts.index(pk)
    k = ip
    while k < len(pts) - 1 and pts[k + 1][1] < pts[k][1]:
        k += 1
    hi = k
    k = ip
    while k > 0 and pts[k - 1][1] < pts[k][1]:
        k -= 1
    lo = k
    side = max(p[1] for j, p in enumerate(pts) if j < lo or j > hi)
    bw = [p[0] for p in pts if p[1] >= pk[1] - 3]
    eff = sum(w) ** 2 / (N * sum(x * x for x in w))
    return side - pk[1], bw[-1] - bw[0], 10 * math.log10(eff)


if __name__ == "__main__":
    d_lam = 12.0 / (299.792458 / 14.25)
    print("распределение          | УБЛ АР, дБ | ширина -3 дБ | потери КИП (1D), дБ | веса")
    for name, w in [("равномерное", [1.0] * 8)] + [
            ("Тейлор %d дБ, n=%d" % (s, n), taylor(8, s, n)) for s, n in
            ((20, 3), (25, 3), (25, 4), (30, 4), (35, 4))]:
        sll, bw, eff = af_stats(w, d_lam)
        print("%-22s | %8.1f  | %9.1f°   | %8.2f            | %s"
              % (name, sll, bw, eff, " ".join("%.3f" % x for x in w)))
