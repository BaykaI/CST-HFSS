# -*- coding: utf-8 -*-
"""Модель "плоские волны + окна" (угловой спектр, физоптика) для листа МП над КОНЕЧНОЙ землёй.
Источник - измеренное поле b0 (верхняя полусфера) как спектр плоских волн от плоскости z = 0.
Лист: проводимость Y = jB*Y0 (B > 0 ёмкость, < 0 индуктивность), окно SxS на высоте hm,
отражение Г = -y/(2+y) по TE/TM (y_TE = jB/cos, y_TM = jB*cos) с учётом угла, локальное окно.
Земля 55x55 на z = 0 отражает (-1) внутри окна, остальное уходит назад (задний лепесток).
Многократные отражения до затухания. Итог: D полная в зените, eta_up, КЭ, ширина ДН.
  prs_ray.py   (запуск с сеткой вариантов внутри)"""
import sys
import numpy as np
from scipy.interpolate import RegularGridInterpolator as RGI

TAG = "b0"
D = np.load(r"C:\WORK\patch24\meta\runs\%s\data.npz" % TAG)
TH, PH, NG = D["theta"].astype(float), D["phi"].astype(float), int(D["ng"])
FFQ = D["ff_freqs"]
import os
N, DX = int(os.environ.get('PRS_N', 1024)), float(os.environ.get('PRS_DX', 3.0))
L = N * DX
xs = np.where(np.arange(N) < N // 2, np.arange(N), np.arange(N) - N) * DX   # начало координат в индексе 0 (как у БПФ)
X, Y = np.meshgrid(xs, xs, indexing="ij")
kv = 2 * np.pi * np.fft.fftfreq(N, d=DX)
KX, KY = np.meshgrid(kv, kv, indexing="ij")
KT = np.hypot(KX, KY)
CP = np.where(KT > 0, KX / np.maximum(KT, 1e-12), 1.0)
SP = np.where(KT > 0, KY / np.maximum(KT, 1e-12), 0.0)
G_HALF = 27.5
TAPER0 = 89.0     # спад спектра источника у скольжения (градусы); 89 - без спада


def grids(fq):
    k = int(np.argmin(np.abs(FFQ - fq)))
    tt = np.arange(0, 91, 5.0); pp = np.arange(0, 365, 5.0)
    Et = np.zeros((len(tt), len(pp)), complex); Ep = np.zeros_like(Et)
    for a, t in enumerate(tt):
        for b, p in enumerate(pp):
            i = np.where((TH[:NG] == t) & (PH[:NG] == (p % 360)))[0][0]
            Et[a, b] = D["Et"][k][i]; Ep[a, b] = D["Ep"][k][i]
    D0 = D["grz"][k] / D["tot"][k]
    P0 = np.abs(Et) ** 2 + np.abs(Ep) ** 2
    ring = (D0 * P0 / P0[0, 0]).mean(axis=1)[:, ]
    ring = (D0 * P0[:, :-1] / P0[0, 0]).mean(axis=1)
    tr = np.radians(tt)
    eta0 = 0.5 * np.trapezoid(ring * np.sin(tr), tr)
    return tt, pp, Et, Ep, D0, eta0


def interp_c(tt, pp, A, th, ph):
    fr = RGI((tt, pp), A.real, bounds_error=False, fill_value=0.0)
    fi = RGI((tt, pp), A.imag, bounds_error=False, fill_value=0.0)
    pts = np.stack([th.ravel(), ph.ravel()], -1)
    return (fr(pts) + 1j * fi(pts)).reshape(th.shape)


class Model:
    def __init__(self, fq):
        self.fq = fq
        self.k = 2 * np.pi * fq / 299.792458
        k = self.k
        self.KZ = np.where(KT < k, np.sqrt(np.maximum(k ** 2 - KT ** 2, 0)) + 0j, -1j * np.sqrt(np.maximum(KT ** 2 - k ** 2, 0)))
        tt, pp, Et, Ep, D0, eta0 = grids(fq)
        self.D0, self.eta0 = D0, eta0
        prop = KT < k * np.sin(np.radians(89.0))
        taper = np.cos(np.clip((np.degrees(np.arcsin(np.minimum(KT / k, 1.0))) - TAPER0) / (89.0 - TAPER0), 0, 1) * np.pi / 2) ** 2 if TAPER0 < 89 else 1.0
        th = np.degrees(np.arcsin(np.minimum(KT / k, 1.0)))
        ph = np.degrees(np.arctan2(KY, KX)) % 360
        Eth = interp_c(tt, pp, Et, th, ph) * prop
        Eph = interp_c(tt, pp, Ep, th, ph) * prop
        cth = np.cos(np.radians(th))
        Er = Eth * 2 * np.pi / (1j * k)
        Ef = Eph * 2 * np.pi / (1j * k * np.maximum(cth, 1e-3))
        self.SX = (Er * CP - Ef * SP) * prop * taper
        self.SY = (Er * SP + Ef * CP) * prop * taper
        # сетка дальнего поля для интегралов
        self.tg = np.arange(0.5, 90, 1.0)
        self.pg = np.arange(0, 360, 4.0)
        T_, P_ = np.meshgrid(self.tg, self.pg, indexing="ij")
        self.T_, self.P_ = T_, P_
        U0, _, _ = self.ff_from_spec(self.SX, self.SY)
        self.Pup0 = self.power(U0)
        self.U00 = self.u_axis(self.SX, self.SY)

    # ---------- спектр <-> поле
    def to_space(self, SX, SY, z):
        f = np.exp(-1j * self.KZ * z)
        return np.fft.ifft2(SX * f), np.fft.ifft2(SY * f)

    def to_spec(self, Ex, Ey):
        return np.fft.fft2(Ex), np.fft.fft2(Ey)

    def ff_from_spec(self, SX, SY):
        """Eth, Eph на сетке (tg, pg) по спектру (интерполяция по kx, ky)."""
        k = self.k
        kx = k * np.sin(np.radians(self.T_)) * np.cos(np.radians(self.P_))
        ky = k * np.sin(np.radians(self.T_)) * np.sin(np.radians(self.P_))
        sx = np.fft.fftshift(SX); sy = np.fft.fftshift(SY); ks = np.fft.fftshift(kv)
        Sx = RGI((ks, ks), sx.real)(np.stack([kx.ravel(), ky.ravel()], -1)) + 1j * RGI((ks, ks), sx.imag)(np.stack([kx.ravel(), ky.ravel()], -1))
        Sy = RGI((ks, ks), sy.real)(np.stack([kx.ravel(), ky.ravel()], -1)) + 1j * RGI((ks, ks), sy.imag)(np.stack([kx.ravel(), ky.ravel()], -1))
        Sx = Sx.reshape(self.T_.shape); Sy = Sy.reshape(self.T_.shape)
        cp, sp = np.cos(np.radians(self.P_)), np.sin(np.radians(self.P_))
        Er = Sx * cp + Sy * sp
        Ef = -Sx * sp + Sy * cp
        Eth = 1j * k / (2 * np.pi) * Er
        Eph = 1j * k / (2 * np.pi) * np.cos(np.radians(self.T_)) * Ef
        return np.abs(Eth) ** 2 + np.abs(Eph) ** 2, Eth, Eph

    def u_axis(self, SX, SY):
        k = self.k
        return np.abs(1j * k / (2 * np.pi)) ** 2 * (np.abs(SX[0, 0]) ** 2 + np.abs(SY[0, 0]) ** 2), SX[0, 0], SY[0, 0]

    def power(self, U):
        tr = np.radians(self.tg)
        return np.sum(U * np.sin(tr)[:, None]) * np.radians(1.0) * np.radians(4.0)

    # ---------- лист
    def gamma_op(self, Ex, Ey, B):
        k = self.k
        FX, FY = self.to_spec(Ex, Ey)
        Fr = FX * CP + FY * SP
        Ff = -FX * SP + FY * CP
        c = self.KZ / k
        c = np.where(np.abs(c) < 1e-3, 1e-3, c)
        yTM = 1j * B * c
        yTE = 1j * B / c
        GTM = -yTM / (2 + yTM)
        GTE = -yTE / (2 + yTE)
        ev = KT >= k * 0.999            # поверхностные волны листа не моделируются
        GTM = np.where(ev, 0, GTM); GTE = np.where(ev, 0, GTE)
        Gr, Gf = GTM * Fr, GTE * Ff
        GX = Gr * CP - Gf * SP
        GY = Gr * SP + Gf * CP
        return np.fft.ifft2(GX), np.fft.ifft2(GY)

    def run(self, hm, sheets, gnd=G_HALF, nb=12, patch_refl=False):
        """sheets: список (полуширина окна, B на 2,45) - окна вложенные, B суммируется (кольца + подложка).
        Возвращает dict метрик."""
        fs = self.fq / 2.45
        Bmap = np.zeros((N, N))
        for hw, B in sheets:
            Bf = B * fs if B >= 0 else B / fs
            Bmap = Bmap + Bf * ((np.abs(X) <= hw) & (np.abs(Y) <= hw))
        # разложим Bmap на области с постоянным B
        levels = [b for b in np.unique(np.round(Bmap, 6)) if abs(b) > 1e-9]
        Wg = ((np.abs(X) <= gnd) & (np.abs(Y) <= gnd)).astype(float)
        Ex, Ey = self.to_space(self.SX, self.SY, hm)       # падающее на лист
        UPx = np.zeros((N, N), complex); UPy = np.zeros((N, N), complex)
        BKx = np.zeros((N, N), complex); BKy = np.zeros((N, N), complex)
        for n in range(nb):
            Sx = np.zeros((N, N), complex); Sy = np.zeros((N, N), complex)
            for b in levels:
                W = (np.abs(Bmap - b) < 1e-6).astype(float)
                gx, gy = self.gamma_op(Ex, Ey, b)
                Sx += W * gx; Sy += W * gy
            UPx += Ex + Sx; UPy += Ey + Sy
            # вниз до земли
            FX, FY = self.to_spec(Sx, Sy)
            Gx, Gy = self.to_space(FX, FY, hm)
            BKx += (1 - Wg) * Gx; BKy += (1 - Wg) * Gy
            Rx, Ry = -Wg * Gx, -Wg * Gy
            FX, FY = self.to_spec(Rx, Ry)
            Ex, Ey = self.to_space(FX, FY, hm)
            if np.sum(np.abs(Ex) ** 2 + np.abs(Ey) ** 2) < 1e-6 * np.sum(np.abs(UPx) ** 2 + np.abs(UPy) ** 2):
                break
        SXu, SYu = self.to_spec(UPx, UPy)
        SXb, SYb = self.to_spec(BKx, BKy)
        Uu, Eth, Eph = self.ff_from_spec(SXu, SYu)
        Ub, _, _ = self.ff_from_spec(SXb, SYb)
        Pu, Pb = self.power(Uu), self.power(Ub)
        Pback0 = self.Pup0 * (1 - self.eta0) / self.eta0
        U0 = np.abs(self.k / (2 * np.pi)) ** 2 * (np.abs(SXu[0, 0]) ** 2 + np.abs(SYu[0, 0]) ** 2)
        Dn = 4 * np.pi * U0 / (Pu + Pb + Pback0)
        D0chk = 4 * np.pi * self.U00[0] / (self.Pup0 + Pback0)
        # КЭ
        ER = (Eth + 1j * Eph) / np.sqrt(2); EL = (Eth - 1j * Eph) / np.sqrt(2)
        r = (np.abs(ER) - np.abs(EL)) / (np.abs(ER) + np.abs(EL) + 1e-30)
        i45 = int(np.argmin(np.abs(self.tg - 44.5)))
        k45 = float(np.min(0.5 * (r[i45] + r[i45 + 1])))
        # на оси по спектру
        ax_x, ax_y = SXu[0, 0], SYu[0, 0]
        ERa = (ax_x - 1j * ax_y); ELa = (ax_x + 1j * ax_y)   # с точностью до знака соглашения
        # ширина ДН по сечениям phi 0/90 из Uu (усреднение по +-)
        self.last = dict(Eth=Eth, Eph=Eph, Uu=Uu)
        return dict(dD=10 * np.log10(Dn / D0chk), D=10 * np.log10(self.D0) + 10 * np.log10(Dn / D0chk),
                    eta=(Pu) / (Pu + Pb + Pback0), back_extra=Pb / (Pu + Pb + Pback0), k45=k45,
                    Prad=(Pu + Pb + Pback0) / (self.Pup0 + Pback0))


if __name__ == "__main__":
    import time
    t0 = time.time()
    M = {f: Model(f) for f in (2.40, 2.45, 2.50)}
    m = M[2.45]
    print("b0 2,45: D0 %.2f дБи eta0 %.3f; время подготовки %.1f с" % (10 * np.log10(m.D0), m.eta0, time.time() - t0))
    # проверка: без листа
    r = m.run(40, [])
    print("без листа: dD %+.2f eta %.3f КЭ45 %.2f" % (r["dD"], r["eta"], r["k45"]))
    # сравнение с бесконечной моделью: большой лист и большая земля
    for hm, B in [(45, -0.5), (45, -1.0), (30, 1.0), (60, 2.0)]:
        r = m.run(hm, [(600, B)], gnd=600)
        print("бескон. hm %d B %+.1f: dD %+.2f eta %.3f КЭ45 %.2f" % (hm, B, r["dD"], r["eta"], r["k45"]))
    print("время %.1f с" % (time.time() - t0))
