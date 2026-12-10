# -*- coding: utf-8 -*-
"""Осесимметричная электростатика (конечные объёмы, неравномерная сетка r-z) для малых ёмкостей в одном слое меди.
Ёмкость перемычки: земля z = 0, штырь r_p от земли до меди шляпы, островок r_a в окне r_b меди шляпы (лист 0,035
на z_h), FR4 eps толщиной t под медью шляпы с отверстием r_p + 0,1, над шляпой воздух. C_j = C(с перемычкой) -
C(без перемычки, окно то же): добавка ёмкости шляпа - земля от перемычки (пФ). Это мера ёмкости перемычки к шляпе для
сравнения вариантов (подтрав, галтель припоя, eps), не элемент цепи.
  python estat.py"""
import math
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

E0 = 8.854e-3   # пФ/мм


def grid1(pts, h_fine, h_coarse, lo, hi, fine_w=1.0):
    """Сетка с мелким шагом h_fine около точек pts (в пределах fine_w) и грубым шагом вдали."""
    xs = [lo]
    x = lo
    while x < hi - 1e-12:
        d = min(abs(x - p) for p in pts) if pts else 1e9
        h = h_fine if d < fine_w else min(h_coarse, h_fine + 0.35 * (d - fine_w))
        x = min(x + h, hi)
        xs.append(x)
    xs = np.array(xs)
    for p in pts:                       # точные узлы в характерных точках
        if lo < p < hi:
            i = int(np.argmin(np.abs(xs - p)))
            xs[i] = p
    return np.unique(np.round(xs, 6))


def solve(r_p=0.4, r_a=0.84, r_b=1.14, z_h=14.866, t=0.764, eps=4.4, tcu=0.035, R=12.0, zt_extra=10.0,
          jumper=True, fillet=0.0, r_f=None, hf=0.15, h=0.01, ztp=None, r_hole=None):
    """Ёмкость шляпа - (земля + перемычка), пФ. fillet: галтель припоя - цилиндр высотой fillet над островком до r_f."""
    Zt = z_h + tcu + zt_extra
    r_hole = r_p + 0.1 if r_hole is None else r_hole
    ztp = z_h + tcu if ztp is None else ztp
    rk = [r_p, r_hole, r_a, r_b]
    if r_f:
        rk.append(r_f)
    zk = [z_h - t, z_h, z_h + tcu, ztp]
    if fillet:
        zk.append(z_h + tcu + fillet)
    r = grid1(rk, h, 0.6, 0.0, R, 0.6)
    z = grid1(zk, h, 0.8, 0.0, Zt, 0.6)
    nr, nz = len(r), len(z)
    N = nr * nz
    idx = lambda i, j: i * nz + j        # noqa: E731
    # eps по ячейкам (i, j) между узлами i..i+1, j..j+1
    rc = 0.5 * (r[1:] + r[:-1])
    zc = 0.5 * (z[1:] + z[:-1])
    EPS = np.ones((nr - 1, nz - 1))
    slab = (zc > z_h - t) & (zc < z_h)
    EPS[np.ix_(rc > r_hole, slab)] = eps
    # проводники: 0 - земля и перемычка, 1 - шляпа
    fix = np.full((nr, nz), np.nan)
    fix[:, 0] = 0.0
    R2, Z2 = np.meshgrid(r, z, indexing="ij")
    hat = (R2 >= r_b - 1e-9) & (Z2 >= z_h - 1e-9) & (Z2 <= z_h + tcu + 1e-9)
    fix[hat] = 1.0
    if jumper:
        pin = (R2 <= r_p + 1e-9) & (Z2 <= ztp + 1e-9)
        isl = (R2 <= r_a + 1e-9) & (Z2 >= z_h - 1e-9) & (Z2 <= z_h + tcu + 1e-9)
        fix[pin | isl] = 0.0
        if fillet:
            rf = r_f if r_f else r_a
            fl = (R2 <= rf + 1e-9) & (Z2 >= z_h - 1e-9) & (Z2 <= z_h + tcu + fillet + 1e-9)
            fix[fl] = 0.0
    # проводимости рёбер (конечные объёмы, ось: 2 pi r)
    rows, cols, vals = [], [], []
    G_edges = []
    # радиальные рёбра (i,j)-(i+1,j): площадь грани 2 pi rc_i * dz_j(доля), eps усредняется по двум ячейкам по z
    dz_lo = np.zeros(nz)
    dz_hi = np.zeros(nz)
    dz_lo[1:] = 0.5 * np.diff(z)
    dz_hi[:-1] = 0.5 * np.diff(z)
    dr_lo = np.zeros(nr)
    dr_hi = np.zeros(nr)
    dr_lo[1:] = 0.5 * np.diff(r)
    dr_hi[:-1] = 0.5 * np.diff(r)
    I, J = np.meshgrid(np.arange(nr - 1), np.arange(nz), indexing="ij")
    I, J = I.ravel(), J.ravel()
    e_lo = np.where(J > 0, EPS[I, np.maximum(J - 1, 0)], 0.0)
    e_hi = np.where(J < nz - 1, EPS[I, np.minimum(J, nz - 2)], 0.0)
    area = 2 * np.pi * rc[I] * (e_lo * dz_lo[J] + e_hi * dz_hi[J])
    Gr = area / (r[I + 1] - r[I])
    a_idx, b_idx = idx(I, J), idx(I + 1, J)
    G_edges.append((a_idx, b_idx, Gr))
    # осевые рёбра (i,j)-(i,j+1): площадь кольца вокруг узла i
    I, J = np.meshgrid(np.arange(nr), np.arange(nz - 1), indexing="ij")
    I, J = I.ravel(), J.ravel()
    e_in = np.where(I > 0, EPS[np.maximum(I - 1, 0), J], 0.0)
    e_out = np.where(I < nr - 1, EPS[np.minimum(I, nr - 2), J], 0.0)
    # площадь кольца: внутренняя половина [r_i - dr_lo, r_i], внешняя [r_i, r_i + dr_hi]
    a_in = np.pi * (r[I] ** 2 - (r[I] - dr_lo[I]) ** 2)
    a_out = np.pi * ((r[I] + dr_hi[I]) ** 2 - r[I] ** 2)
    Gz = (e_in * a_in + e_out * a_out) / (z[J + 1] - z[J])
    G_edges.append((idx(I, J), idx(I, J + 1), Gz))
    A_ = np.concatenate([g[0] for g in G_edges])
    B_ = np.concatenate([g[1] for g in G_edges])
    W_ = np.concatenate([g[2] for g in G_edges])
    L = sp.coo_matrix((np.concatenate([W_, W_, -W_, -W_]),
                       (np.concatenate([A_, B_, A_, B_]), np.concatenate([A_, B_, B_, A_]))), shape=(N, N)).tocsr()
    fv = fix.ravel()
    known = ~np.isnan(fv)
    unk = np.where(~known)[0]
    kn = np.where(known)[0]
    Luu = L[unk][:, unk]
    Luk = L[unk][:, kn]
    V = np.array(fv)
    V[unk] = spla.spsolve(Luu.tocsc(), -Luk @ fv[kn])
    dV = V[A_] - V[B_]
    C = float(np.sum(W_ * dV ** 2)) * E0
    return C, (nr, nz)


def cj(**kw):
    c1, n1 = solve(jumper=True, **kw)
    c0, n0 = solve(jumper=False, **kw)
    return c1 - c0


if __name__ == "__main__":
    for h in (0.02, 0.01):
        print("сетка %.3f: старое кольцо r0,84/0,30 C_j %.4f пФ" % (h, cj(r_a=0.84, r_b=1.14, h=h)))

