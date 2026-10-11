# -*- coding: utf-8 -*-
"""Постобработка решётки N x N: S-матрица -> активный КСВН при фазировании.

  post_arr.py <проект.cst> <N> [f0=14.25]

1) Читает все S(i,j) (комплексные) -> work/<проект>_S.npz (кэш).
2) Для лучей (theta0, phi0) задаёт фазы портов как у фазовращателей: рассчитаны
   на f0 и неизменны по частоте  a_n = exp(-j k0 (x_n u + y_n v)),
   u = sin(th)cos(ph), v = sin(th)sin(ph).
   Активный коэффициент отражения порта m: G_m(f) = sum_n S_mn(f) a_n / a_m.
3) Печатает худший активный КСВН в 13,5-15 ГГц: по всем элементам и по
   внутренним (без крайнего ряда), пишет таблицу и карту КСВН по элементам.
"""
import math
import sys
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\viv")
BAND = (13.5, 15.0)
BEAMS = [(0, 0), (15, 0), (30, 0), (15, 90), (30, 90), (30, 45)]


def read_S(prj, N):
    cache = prj.with_name(prj.stem + "_S.npz")
    if cache.exists():
        z = np.load(cache)
        return z["f"], z["S"]
    import cst.results as cr
    m3 = cr.ProjectFile(str(prj), allow_interactive=True).get_3d()
    names = set(m3.get_tree_items())
    P = N * N

    def name(i, j):
        n = "1D Results\\S-Parameters\\S%d,%d" % (i, j)
        return n if n in names else "1D Results\\S-Parameters\\S%d(1),%d(1)" % (i, j)

    # какие порты возбуждались (есть столбец S(*, j))
    excited = [j for j in range(1, P + 1) if name(1, j) in names]
    f, S = None, None
    for j in excited:
        for i in range(1, P + 1):
            it = m3.get_result_item(name(i, j))
            y = np.array([complex(v) for v in it.get_ydata()])
            if S is None:
                f = np.array(it.get_xdata())
                S = np.zeros((len(f), P, P), complex)
            S[:, i - 1, j - 1] = y
    if len(excited) < P:
        # восстановление по симметрии x -> -x, y -> -y (поле E_x при отражении
        # меняет знак у всех портов одинаково, произведение знаков = +1)
        def mirror(k, mx, my):
            i, j = k % N, k // N
            return (j if not my else N - 1 - j) * N + (i if not mx else N - 1 - i)
        ex0 = set(e - 1 for e in excited)
        for n in range(P):
            if n in ex0:
                continue
            for mx in (0, 1):
                for my in (0, 1):
                    if mirror(n, mx, my) in ex0:
                        break
                else:
                    continue
                break
            nn = mirror(n, mx, my)
            for m in range(P):
                S[:, m, n] = S[:, mirror(m, mx, my), nn]
        print("возбуждено портов %d, остальные %d столбцов - по симметрии" % (len(excited), P - len(excited)))
    np.savez(cache, f=f, S=S)
    return f, S


def main():
    prj = Path(sys.argv[1])
    N = int(sys.argv[2])
    opts = dict(a.split("=", 1) for a in sys.argv[3:] if "=" in a)
    f0 = float(opts.get("f0", 14.25))
    d = float(opts.get("d", 12.0))
    f, S = read_S(prj, N)
    idx = np.arange(N * N)
    xi = (idx % N - (N - 1) / 2) * d
    yj = (idx // N - (N - 1) / 2) * d
    inner = (idx % N > 0) & (idx % N < N - 1) & (idx // N > 0) & (idx // N < N - 1)
    band = (f >= BAND[0]) & (f <= BAND[1])
    k0 = 2 * math.pi * f0 * 1e9 / 299792458.0 * 1e-3      # рад/мм
    lines = ["луч (theta, phi) | худший акт. КСВН: все элементы | внутренние | средний по внутренним"]
    maps = {}
    for th, ph in BEAMS:
        u = math.sin(math.radians(th)) * math.cos(math.radians(ph))
        v = math.sin(math.radians(th)) * math.sin(math.radians(ph))
        a = np.exp(-1j * k0 * (xi * u + yj * v))
        G = np.einsum("fmn,n->fm", S, a) / a[None, :]
        vs = (1 + np.abs(G)) / (1 - np.clip(np.abs(G), 0, 0.999))
        vb = vs[band]
        worst_el = vb.max(axis=0)                          # по частоте, для каждого элемента
        maps[(th, ph)] = worst_el.reshape(N, N)
        lines.append("  (%2d, %2d)          | %.3f (элемент %d)          | %.3f      | %.3f"
                     % (th, ph, worst_el.max(), worst_el.argmax() + 1, worst_el[inner].max(),
                        worst_el[inner].mean()))
    txt = "\n".join(lines)
    print(txt)
    (W / (prj.stem + "_active.txt")).write_text(txt, encoding="utf-8")
    np.savez(W / (prj.stem + "_maps.npz"), **{"%d_%d" % k: v for k, v in maps.items()})
    # связь соседей на f0 - для понимания
    i0 = np.argmin(abs(f - f0))
    c = (N // 2) * N + N // 2
    print("связь центрального элемента %d с соседями на %.2f ГГц: по X %.1f дБ, по Y %.1f дБ, S11 %.1f дБ"
          % (c + 1, f[i0], 20 * np.log10(abs(S[i0, c, c + 1])), 20 * np.log10(abs(S[i0, c, c + N])),
             20 * np.log10(abs(S[i0, c, c]))))


if __name__ == "__main__":
    main()
