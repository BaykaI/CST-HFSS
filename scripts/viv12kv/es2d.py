# -*- coding: utf-8 -*-
"""2D электростатика сечения двухпроводной линии (горло Вивальди): волновое сопротивление и поле при напряжении U.

Сечение в плоскости (x, z): линия вдоль y. Четверть области x >= 0, z >= 0:
  x = 0 — нечётная симметрия (потенциал 0, дифференциальный режим, проводники +-U/2),
  z = 0 — чётная симметрия (нормальная производная 0).
Неравномерная тензорная сетка, конечные объёмы (eps задаётся в ячейках), Дирихле 0 на дальней границе.
Проводники и диэлектрики — функции-маски от (x, z) (массивы), см. примеры внизу.
"""
import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spl

C0 = 299792458.0
EPS0 = 8.8541878128e-12


def graded(fine_end, h, far, ratio=1.08, start=0.0):
    """Узлы: равномерно с шагом h от start до fine_end, дальше геометрически до far."""
    n = int(round((fine_end - start) / h))
    a = list(start + h * np.arange(n + 1))
    step = h
    while a[-1] < far:
        step *= ratio
        a.append(a[-1] + step)
    return np.array(a)


def solve(x, z, cond, eps_fn, U=1.0):
    """cond(X, Z) -> массив потенциалов (nan вне проводников) в узлах; eps_fn(Xc, Zc) -> eps в центрах ячеек.
    Возвращает dict: V (узлы), C (Ф/м, полная линия), Ex, Ez, |E| в центрах ячеек, eps ячеек."""
    nx, nz = len(x), len(z)
    X, Z = np.meshgrid(x, z, indexing="ij")
    Vfix = cond(X, Z)                       # nan = свободный узел
    Vfix[0, :] = 0.0                        # x = 0: нечётная симметрия
    Vfix[-1, :] = np.where(np.isnan(Vfix[-1, :]), 0.0, Vfix[-1, :])
    Vfix[:, -1] = np.where(np.isnan(Vfix[:, -1]), 0.0, Vfix[:, -1])
    xc, zc = 0.5 * (x[1:] + x[:-1]), 0.5 * (z[1:] + z[:-1])
    Xc, Zc = np.meshgrid(xc, zc, indexing="ij")
    ec = eps_fn(Xc, Zc)                      # (nx-1, nz-1)
    hx, hz = np.diff(x), np.diff(z)
    # горизонтальные рёбра (i,j)-(i+1,j): ячейки (i, j-1) и (i, j)
    ecp = np.zeros((nx - 1, nz + 1))
    ecp[:, 1:-1] = ec
    hzp = np.concatenate([[0.0], hz, [0.0]])
    ax = (ecp[:, :-1] * hzp[None, :-1] / 2 + ecp[:, 1:] * hzp[None, 1:] / 2) / hx[:, None]    # (nx-1, nz)
    ecq = np.zeros((nx + 1, nz - 1))
    ecq[1:-1, :] = ec
    hxp = np.concatenate([[0.0], hx, [0.0]])
    az = (ecq[:-1, :] * hxp[:-1, None] / 2 + ecq[1:, :] * hxp[1:, None] / 2) / hz[None, :]    # (nx, nz-1)
    idx = -np.ones((nx, nz), dtype=np.int64)
    free = np.isnan(Vfix)
    idx[free] = np.arange(free.sum())
    N = int(free.sum())
    rows, cols, vals = [], [], []
    b = np.zeros(N)
    diag = np.zeros(N)

    def add_edges(i1, j1, i2, j2, a):
        # ребро между узлами (i1,j1) и (i2,j2) с коэффициентом a (массивы одинаковой формы)
        p, q = idx[i1, j1], idx[i2, j2]
        fp, fq = p >= 0, q >= 0
        # оба свободны
        m = fp & fq
        rows.extend([p[m], q[m]]); cols.extend([q[m], p[m]]); vals.extend([-a[m], -a[m]])
        np.add.at(diag, p[fp], a[fp])
        np.add.at(diag, q[fq], a[fq])
        # один фиксирован
        m1 = fp & ~fq
        np.add.at(b, p[m1], a[m1] * Vfix[i2, j2][m1])
        m2 = fq & ~fp
        np.add.at(b, q[m2], a[m2] * Vfix[i1, j1][m2])

    I, J = np.meshgrid(np.arange(nx - 1), np.arange(nz), indexing="ij")
    add_edges(I, J, I + 1, J, ax)
    I, J = np.meshgrid(np.arange(nx), np.arange(nz - 1), indexing="ij")
    add_edges(I, J, I, J + 1, az)
    rows.append(np.arange(N)); cols.append(np.arange(N)); vals.append(diag)
    A = sp.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(N, N))
    sol = spl.spsolve(A.tocsc(), b)
    V = Vfix.copy()
    V[free] = sol
    # энергия четверти (на ед. длины, без eps0, мм сокращаются: 2D)
    W = 0.5 * (np.sum(ax * np.diff(V, axis=0) ** 2) + np.sum(az * np.diff(V, axis=1) ** 2))
    Wtot = 4 * W * EPS0                      # Дж/м при потенциалах +-U/2
    C = 2 * Wtot / U ** 2                    # Ф/м
    # поле в центрах ячеек (В/мм при x,z в мм)
    Vc_x = 0.5 * (np.diff(V, axis=0)[:, :-1] + np.diff(V, axis=0)[:, 1:]) / hx[:, None]
    Vc_z = 0.5 * (np.diff(V, axis=1)[:-1, :] + np.diff(V, axis=1)[1:, :]) / hz[None, :]
    E = np.hypot(Vc_x, Vc_z)
    return dict(V=V, C=C, Ex=-Vc_x, Ez=-Vc_z, E=E, eps=ec, xc=xc, zc=zc, x=x, z=z)


def line(x, z, cond, eps_fn, U=1.0):
    """Z0 линии и поле при напряжении U между проводниками (проводники в cond заданы на +U/2)."""
    r = solve(x, z, cond, eps_fn, U)
    r0 = solve(x, z, cond, lambda X, Z: np.ones_like(X), U)
    Z0 = 1.0 / (C0 * np.sqrt(r["C"] * r0["C"]))
    r["Z0"] = Z0
    r["eeff"] = r["C"] / r0["C"]
    return r


def rect(X, Z, x0, x1, z0, z1):
    return (X >= x0) & (X <= x1) & (Z >= z0) & (Z <= z1)


def rounded_rect(X, Z, x0, x1, z0, z1, r):
    """Прямоугольник со скруглёнными рёбрами радиуса r (в сечении)."""
    m = rect(X, Z, x0, x1, z0, z1)
    if r <= 0:
        return m
    cx = np.clip(X, x0 + r, x1 - r)
    cz = np.clip(Z, z0 + r, z1 - r)
    return m & ((X - cx) ** 2 + (Z - cz) ** 2 <= r * r + 1e-12)


if __name__ == "__main__":
    # Проверка: сечение горла статьи — пластины 9 x 3 мм (x 1..10, z -1,5..1,5), зазор 2 мм, PLA 2 x 6 (eps 2,75)
    x = np.unique(np.concatenate([graded(14.0, 0.02, 400.0)]))
    z = graded(8.0, 0.02, 400.0)
    U = 12400.0

    def cond(X, Z):
        V = np.full(X.shape, np.nan)
        V[rect(X, Z, 1.0, 10.0, -1.0, 1.5)] = U / 2
        return V

    def eps_pla(X, Z):
        e = np.ones_like(X)
        e[rect(X, Z, 0.0, 1.0, 0.0, 3.0)] = 2.75
        return e

    for nm, ef in (("воздух", lambda X, Z: np.ones_like(X)), ("PLA 2x6", eps_pla)):
        r = line(x, z, cond, ef, U)
        E = r["E"] / 1e3                      # кВ/мм
        air = r["eps"] < 1.01
        print("%-8s Z0 = %6.1f Ом  eeff = %.2f  Emax воздух = %.1f кВ/мм  Emax диэл = %.1f кВ/мм  (при %.1f кВ)"
              % (nm, r["Z0"], r["eeff"], E[air].max(), E[~air].max() if (~air).any() else 0, U / 1e3))
