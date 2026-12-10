# -*- coding: utf-8 -*-
"""Осесимметричная электростатика (конечные объёмы на неравномерной сетке r-z): матрица ёмкостей проводников,
заданных прямоугольниками в (r, z). Используется для ёмкости ввода C_f (островок r_i в окне r_i + s_f диска) и для
сверки с ёмкостью перемычки (estat.py ветки S1).
  python -B axcap.py         таблица C_f(r_i) для уровней варианта S1_e2"""
import math
import sys

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as spla

E0 = 8.854e-3   # пФ/мм


def grid1(pts, h_fine, h_coarse, lo, hi, fine_w=0.6, grow=0.35):
    xs = [lo]
    x = lo
    while x < hi - 1e-12:
        d = min(abs(x - p) for p in pts) if pts else 1e9
        h = h_fine if d < fine_w else min(h_coarse, h_fine + grow * (d - fine_w))
        x = min(x + h, hi)
        xs.append(x)
    xs = np.array(xs)
    for p in pts:
        if lo < p < hi:
            i = int(np.argmin(np.abs(xs - p)))
            xs[i] = p
    return np.unique(np.round(xs, 6))


def capmatrix(conds, diels, R, Z, rk, zk, h=0.02, hc=1.0):
    """conds: список проводников, каждый - список прямоугольников (r1, r2, z1, z2); diels: [(r1, r2, z1, z2, eps)].
    Граница r = R и z = Z, z = 0: потенциал 0 (земля, проводник с индексом -1). Возвращает матрицу Максвелла C (пФ)."""
    r = grid1(rk, h, hc, 0.0, R)
    z = grid1(zk, h, hc, 0.0, Z)
    nr, nz = len(r), len(z)
    N = nr * nz
    rc = 0.5 * (r[1:] + r[:-1])
    zc = 0.5 * (z[1:] + z[:-1])
    EPS = np.ones((nr - 1, nz - 1))
    for (r1, r2, z1, z2, e) in diels:
        EPS[np.ix_((rc > r1) & (rc < r2), (zc > z1) & (zc < z2))] = e
    R2, Z2 = np.meshgrid(r, z, indexing="ij")
    owner = np.full((nr, nz), -2, int)          # -2 свободный узел, -1 земля, k - проводник
    owner[:, 0] = -1
    owner[-1, :] = -1
    owner[:, -1] = -1
    for k, boxes in enumerate(conds):
        for (r1, r2, z1, z2) in boxes:
            m = (R2 >= r1 - 1e-9) & (R2 <= r2 + 1e-9) & (Z2 >= z1 - 1e-9) & (Z2 <= z2 + 1e-9)
            owner[m] = k
    idx = lambda i, j: i * nz + j        # noqa: E731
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
    Gr = 2 * np.pi * rc[I] * (e_lo * dz_lo[J] + e_hi * dz_hi[J]) / (r[I + 1] - r[I])
    A1, B1 = idx(I, J), idx(I + 1, J)
    I, J = np.meshgrid(np.arange(nr), np.arange(nz - 1), indexing="ij")
    I, J = I.ravel(), J.ravel()
    e_in = np.where(I > 0, EPS[np.maximum(I - 1, 0), J], 0.0)
    e_out = np.where(I < nr - 1, EPS[np.minimum(I, nr - 2), J], 0.0)
    a_in = np.pi * (r[I] ** 2 - (r[I] - dr_lo[I]) ** 2)
    a_out = np.pi * ((r[I] + dr_hi[I]) ** 2 - r[I] ** 2)
    Gz = (e_in * a_in + e_out * a_out) / (z[J + 1] - z[J])
    A2, B2 = idx(I, J), idx(I, J + 1)
    A_ = np.concatenate([A1, A2])
    B_ = np.concatenate([B1, B2])
    W_ = np.concatenate([Gr, Gz])
    Lm = sp.coo_matrix((np.concatenate([W_, W_, -W_, -W_]),
                        (np.concatenate([A_, B_, A_, B_]), np.concatenate([A_, B_, B_, A_]))), shape=(N, N)).tocsr()
    ow = owner.ravel()
    unk = np.where(ow == -2)[0]
    kn = np.where(ow != -2)[0]
    Luu = Lm[unk][:, unk].tocsc()
    Luk = Lm[unk][:, kn]
    lu = spla.splu(Luu)
    nc = len(conds)
    C = np.zeros((nc, nc))
    for k in range(nc):
        fv = np.where(ow == k, 1.0, 0.0)
        V = fv.copy()
        V[unk] = lu.solve(-(Luk @ fv[kn]))
        for m in range(nc):
            # заряд на проводнике m при V_k = 1: Q_m = сумма по рёбрам, выходящим из узлов m, W (V_m - V_nb)
            q = 0.0
            sa = ow[A_] == m
            sb = ow[B_] == m
            q += float(np.sum(W_[sa & ~sb] * (V[A_][sa & ~sb] - V[B_][sa & ~sb])))
            q += float(np.sum(W_[sb & ~sa] * (V[B_][sb & ~sa] - V[A_][sb & ~sa])))
            C[m, k] = q * E0
    return C, (nr, nz)


# уровни варианта S1_e2 от z_top (верх FR4 нижней платы), мм
LV = dict(gnd=0.0, hb=13.828, h_hat=14.592, b3=19.601, hd=20.365, tcu=0.035, zport=0.535)


def cf_feed(r_i, s_f=0.30, r_d=28.435, r_hs=1.65, r_f=0.65, eps=4.4, lv=None, a_hat=55.9, a_db=34.3, h=0.02,
            t_db=None, t_hb=None):
    """Ёмкости островка ввода (вместе со штырём питания): к диску (C_f, взаимная), к шляпе, к земле, пФ.
    Квадратные платы и медь заменены кругами той же площади (a_hat, a_db). Диск и шляпа - отдельные проводники."""
    lv = dict(LV if lv is None else lv)
    tc = lv["tcu"]
    zg0 = lv["gnd"] + tc
    hb, hh, b3, hd = lv["hb"], lv["h_hat"], lv["b3"], lv["hd"]
    if t_hb is not None:
        hb = hh - t_hb
    if t_db is not None:
        b3 = hd - t_db
    feed = [(0.0, r_f, lv["zport"], hd + tc), (0.0, r_i, hd, hd + tc)]
    disk = [(r_i + s_f, r_d, hd, hd + tc)]
    hat = [(r_hs, a_hat, hh, hh + tc)]
    gnd = [(0.0, a_hat, 0.0, zg0)]
    diels = [(r_f, a_hat, hb, hh, eps), (r_f, a_db, b3, hd, eps)]
    R = a_hat + 25.0
    Zt = hd + 25.0
    rk = [r_f, r_i, r_i + s_f, r_hs, r_d, a_db, a_hat]
    zk = [zg0, lv["zport"], hb, hh, hh + tc, b3, hd, hd + tc]
    C, n = capmatrix([feed, disk, hat, gnd], diels, R, Zt, rk, zk, h=h)
    return dict(Cf=-C[0, 1], Ch=-C[0, 2], Cg=-C[0, 3], Cself=C[0, 0], n=n)


if __name__ == "__main__":
    rr = [float(x) for x in sys.argv[1:]] or [2.925, 3.5, 4.0, 4.5, 5.0, 6.0, 7.0]
    for ri in rr:
        d = cf_feed(ri)
        print("r_i %.3f: C_f %.4f, к шляпе %.4f, к земле %.4f, всего %.4f пФ, сетка %s" % (
            ri, d["Cf"], d["Ch"], d["Cg"], d["Cself"], d["n"]), flush=True)
