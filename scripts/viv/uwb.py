# -*- coding: utf-8 -*-
"""СШП-анализ ФАР во временной области (мгновенная полоса 13.5-15 ГГц, одна настройка на всю полосу).
Уставки (m, m_a, задержки квадрантов) - как в sysmodel2 (cpl noatt ttd tbits=4 dline=1), на F0.
Сеть решается на плотной сетке частот: ответвители -> каналы (channel.py) -> решётка S.
Диаграммы элементов: 13.5 / 14.25 / 15 ГГц, между ними - интерполяция после снятия геометрической фазы.
  - двусторонний отклик H(f)^2 в направлении луча -> профиль дальности (окно Тейлора 30 дБ):
    разрешение по уровню -3 дБ, максимальный боковой лепесток дальности, размытие;
  - неравномерность АЧХ, отклонение ФЧХ от линейной, разброс группового запаздывания;
  - моноимпульс: Δ/Σ при отклонении ±0.5..2° от луча по частотам -> крутизна и смещение нуля.

  uwb.py [поднабор ключей sysmodel2, по умолчанию cpl noatt ttd tbits=4 dline=1]"""
import math
import os
import sys
from pathlib import Path

import numpy as np

os.environ.setdefault("CORE_FMT", "core_s3.8_M4pi1200_Lf60_Mp1200_Lp6.38_m%+.2f")
os.environ.setdefault("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_s3.8_La20_Rs100_m%g")
os.environ.setdefault("TR_TAG", "trS38_full")
KEYS = sys.argv[1:] or ["cpl", "noatt", "ttd", "tbits=4", "dline=1"]
sys.argv = [sys.argv[0]] + KEYS
sys.path.insert(0, r"C:\WORK\viv")
sys.path.insert(0, r"C:\WORK\fps")
import sysmodel2 as sm
from channel import Channel, load
from taylor import taylor

FD = np.linspace(13.5, 15.0, 61)
nd = len(FD)
C0 = sm.C0

# ---------------- плотная сеть
chd = Channel(FD)
kS = np.array([np.argmin(abs(sm.fS - q)) for q in FD])
SAd = np.array([sm.SA_all[k] for k in kS])


def tee_d(tag):
    _, S, pm = load(tag, FD)
    order = [pm.index((p, 1)) for p in (1, 2, 3)]
    S = S[:, order][:, :, order]
    if sm.QC and tag[0] in "cr":                     # постоянная 90° секция на прямом плече (как в sysmodel2)
        L = np.diag([1, np.exp(-1j * sm.QC_PH), 1])
        S = np.einsum("ij,fjk,kl->fil", L, S, L)
    return S


_s4 = "4" if "cpl4" in sys.argv[1:] else ""
_ct = os.environ.get("CPL_TAGS", "").split(",") if os.environ.get("CPL_TAGS") else ["cA" + _s4, "cB" + _s4, "cC" + _s4]
TA, TB, TC = (tee_d(_ct[0] + "_full"), tee_d(_ct[1] + "_full"), tee_d(_ct[2] + "_full")) if sm.CPL else \
    (tee_d("dA_full"), tee_d("dB_full"), tee_d("dC_full"))
QD = sm.quadrant_divider(TA, TB, TC, (tee_d("rbA2_full"), tee_d("rbB_full"), tee_d("rbC_full")) if sm.RIB else None)
D_ii = np.zeros((nd, 4, 4), complex)
D_io = np.zeros((nd, 4, 64), complex)
D_oi = np.zeros((nd, 64, 4), complex)
D_oo = np.zeros((nd, 64, 64), complex)
for q in range(4):
    el = np.where(sm.quad == q)[0]
    loc = 1 + 4 * sm.rx[el] + sm.ry[el]
    D_ii[:, q, q] = QD[:, 0, 0]
    D_io[:, q, el] = QD[:, 0, loc]
    D_oi[:, el, q] = QD[:, loc, 0]
    for a, pa in zip(el, loc):
        D_oo[:, a, el] = QD[:, pa, loc]


if sm.COMP:
    _, _Hd, _pm = load("cD4b_full" if "hyb=4" in sys.argv[1:] else "cD_full", FD)
    _o = [_pm.index((p, 1)) for p in (1, 2, 3, 4)]
    HCDd = _Hd[:, _o][:, :, _o]
    _kc = nd // 2


def network_d(m, ma, a_q, qdel):
    """Волны на портах излучателей на всех частотах FD. -> [nd, 64]."""
    C = np.array([chd.S(mi, ai) for mi, ai in zip(m, ma)])         # [64, nd, 2, 2]
    out = np.zeros((nd, 64), complex)
    for k in range(nd):
        c11, c21, c12, c22 = C[:, k, 0, 0], C[:, k, 1, 0], C[:, k, 0, 1], C[:, k, 1, 1]
        S = SAd[k]
        Xa = np.linalg.solve(np.eye(64) - c22[:, None] * S, np.diag(c21))
        S_L = np.diag(c11) + (c12[:, None] * S) @ Xa
        if sm.COMP:                                                   # сравнивающее устройство + ЛЗ
            M = np.linalg.solve(np.eye(64) - D_oo[k] @ S_L, D_oi[k])
            S_Q = D_ii[k] + D_io[k] @ S_L @ M
            Cm = sm.comparator_S(FD[k], HCDd[k], qdel, HCDd[_kc])
            pe = sm._cport(a_q)
            aq = np.linalg.solve(np.eye(4) - Cm[:4, :4] @ S_Q, Cm[:4, pe])
            out[k] = Xa @ (M @ aq)
            continue
        if sm.TBITS:
            qd = qdel - qdel.min()
            aq = a_q * np.exp(1j * qd * (1 + sm.DLINE * (FD[k] / sm.F0 - 1)))
        else:
            aq = a_q * np.exp(1j * qdel * FD[k] / sm.F0)
        a_ch = np.linalg.solve(np.eye(64) - D_oo[k] @ S_L, D_oi[k] @ aq)
        out[k] = Xa @ a_ch
    return out


# ---------------- диаграммы элементов на FD в заданных направлениях
PAT = {1: (sm.Et, sm.Ep, sm.cal)}
PAT.update(sm.EDGE)
F3 = sm.FR


def elem_field(th, ph):
    """Поле элементов в направлении (th, ph) на всех FD: [nd, 64, 2] (Eθ, Eφ), нормировка cal."""
    u = math.sin(math.radians(th)) * math.cos(math.radians(ph))
    v = math.sin(math.radians(th)) * math.sin(math.radians(ph))
    # ближайшая точка сетки диаграмм + билинейно не нужно: берём точное направление из сетки, если есть
    j = int(np.argmin((sm.u - u) ** 2 + (sm.v - v) ** 2))
    u, v = sm.u[j], sm.v[j]
    E3 = []
    for k in range(3):
        e1, e2, cc = PAT[k]
        kk = 2 * math.pi * F3[k] / C0
        geo = np.exp(-1j * kk * (sm.xi * u + sm.yj * v))            # снять геометрическую фазу
        E3.append(np.stack([e1[:, j] * geo, e2[:, j] * geo], -1) * math.sqrt(cc))
    E3 = np.array(E3)                                              # [3, 64, 2]
    amp = np.abs(E3)
    pha = np.unwrap(np.angle(E3), axis=0)
    # точная квадратичная интерполяция по трём частотам (веса Лагранжа)
    L = np.array([[np.prod([(f - F3[m_]) / (F3[i_] - F3[m_]) for m_ in range(3) if m_ != i_]) for i_ in range(3)]
                  for f in FD])                                    # [nd, 3]
    A = np.einsum("ki,inc->knc", L, amp)
    Pp = np.einsum("ki,inc->knc", L, pha)
    kk = 2 * math.pi * FD / C0
    geo = np.exp(1j * np.outer(kk, sm.xi * u + sm.yj * v))         # [nd, 64]
    return A * np.exp(1j * Pp) * geo[:, :, None], float(sm.th[j]), float(sm.ph[j])


def response(aA, Ef, phd):
    """Комплексное поле решётки по частотам, кополяризация Людвиг-3 для поляризации x:
    E_co = Eθ cosφ - Eφ sinφ (фаза сохраняется, знак Δ не теряется)."""
    Evec = np.einsum("kn,knc->kc", aA, Ef)                        # [nd, 2]
    c, s_ = math.cos(math.radians(phd)), math.sin(math.radians(phd))
    return Evec[:, 0] * c - Evec[:, 1] * s_


def range_profile(H2, pad=64, win_sll=30):
    """Профиль дальности по двустороннему отклику H2(f) с окном Тейлора. -> (r, |p| дБ норм.)."""
    w = np.array(taylor(nd, win_sll, 4))
    x = H2 * w
    N = nd * pad
    p = np.fft.fftshift(np.fft.ifft(x, N))
    df = (FD[1] - FD[0]) * 1e9
    t = (np.arange(N) - N // 2) / (N * df)
    r = t * 299792458.0 / 2 * 100                                  # см (двусторонний путь)
    pa = np.abs(p) / np.abs(p).max()
    return r, 20 * np.log10(pa + 1e-12)


def metrics_zone(r, pdb, rz):
    """Ширина -3 дБ и максимум вне зоны |r - r_пика| > rz (rz - первый нуль идеального отклика)."""
    i0 = int(np.argmax(pdb))
    l, h = i0, i0
    while l > 0 and pdb[l] > -3:
        l -= 1
    while h < len(pdb) - 1 and pdb[h] > -3:
        h += 1
    return r[h] - r[l], pdb[np.abs(r - r[i0]) > rz].max()


def metrics(r, pdb):
    i0 = int(np.argmax(pdb))
    # ширина по -3 дБ
    l = i0
    while l > 0 and pdb[l] > -3:
        l -= 1
    h = i0
    while h < len(pdb) - 1 and pdb[h] > -3:
        h += 1
    w3 = r[h] - r[l]
    # первый нуль/минимум по обе стороны -> максимальный боковой лепесток вне главного
    l2 = l
    while l2 > 0 and pdb[l2 - 1] < pdb[l2]:
        l2 -= 1
    h2 = h
    while h2 < len(pdb) - 1 and pdb[h2 + 1] < pdb[h2]:
        h2 += 1
    side = np.concatenate([pdb[:l2], pdb[h2 + 1:]])
    return w3, side.max(), r[i0]


if __name__ == "__main__":
    print("Ключи:", " ".join(KEYS), "| сетка %d частот %.2f-%.2f ГГц" % (nd, FD[0], FD[-1]))
    ideal_r, ideal_p = range_profile(np.ones(nd))
    iw, isl, _ = metrics(ideal_r, ideal_p)
    _i0 = int(np.argmax(ideal_p))
    _h = _i0
    while _h < len(ideal_p) - 1 and ideal_p[_h + 1] < ideal_p[_h]:
        _h += 1
    RZ = ideal_r[_h] - ideal_r[_i0]                                  # первый нуль идеала, см
    print("Зона главного лепестка: ±%.1f см (первый нуль идеала)" % RZ)
    print("Идеал (плоский отклик, окно Тейлора 30 дБ): разрешение %.1f см, боковой лепесток %.1f дБ" % (iw, isl))
    print("  луч     | АЧХ Σ (2 стороны), дБ разброс | ФЧХ: откл. от линейной, ° | ГЗ разброс, пс | "
          "разрешение, см | лепестки дальн. вне ±RZ, дБ | то же после калибровки | Δ/Σ крутизна разброс, % | смещ. нуля, °")
    for th0, ph0 in ((0, 0), (30, 0), (30, 90), (30, 45)):
        m, ma, uu, vv, t = sm.steer(th0, ph0)
        qdel = sm.QDEL.copy()
        aS = network_d(m, ma, sm.Q["sum"], qdel)
        Ef, tt, pp = elem_field(th0, ph0)
        Hs = response(aS, Ef, pp)
        H2 = Hs ** 2
        amp = 20 * np.log10(np.abs(H2))
        phs = np.unwrap(np.angle(H2))
        fit = np.polyfit(FD, phs, 1)
        dev = np.degrees(phs - np.polyval(fit, FD))
        gd = -np.gradient(phs, FD * 2 * np.pi * 1e9) * 1e12             # пс
        r, pdb = range_profile(H2 / np.exp(1j * np.polyval(fit, FD)))
        w3, sl = metrics_zone(r, pdb, RZ)
        # калибровка детерминированной дисперсии тракта: ФЧХ - полином 3-й степени, АЧХ - 2-й
        cfit_p = np.polyfit(FD - sm.F0, phs, 3)
        cfit_a = np.polyfit(FD - sm.F0, np.log(np.abs(H2)), 2)
        H2c = H2 / np.exp(np.polyval(cfit_a, FD - sm.F0) + 1j * np.polyval(cfit_p, FD - sm.F0))
        rc, pdbc = range_profile(H2c)
        w3c, slc = metrics_zone(rc, pdbc, RZ)
        # одна калибровка на все лучи: коррекция, снятая на луче (0, 0)
        if th0 == 0:
            CAL0 = (cfit_a, cfit_p)
        H2g = H2 / np.exp(np.polyval(CAL0[0], FD - sm.F0) + 1j * np.polyval(CAL0[1], FD - sm.F0))
        H2g = H2g / np.exp(1j * np.polyval(np.polyfit(FD, np.unwrap(np.angle(H2g)), 1), FD))
        rg, pdbg = range_profile(H2g)
        w3g, slg = metrics_zone(rg, pdbg, RZ)
        print("      общая калибровка по лучу (0,0): разрешение %.1f см, лепестки вне ±RZ %.1f дБ" % (w3g, slg))
        # моноимпульс в плоскости сканирования (для 0° - азимут)
        key = "el" if ph0 == 90 else "az"
        aD = network_d(m, ma, sm.Q[key], qdel)
        dphi = 0.0 if key == "az" else 90.0
        offs = np.array([-4.0, -2.0, 2.0, 4.0]) if ph0 == 45 else np.array([-2.0, -1.0, 1.0, 2.0])   # по узлам сетки диаграмм
        R = []
        for d in offs:
            # отклонение в плоскости (φ=dphi): для луча 0 - по θ с φ=0/180
            if th0 == 0:
                thd, phd = abs(d), (dphi if d > 0 else dphi + 180)
            else:
                thd, phd = th0 + d, ph0
            Efo, _, pho = elem_field(thd, phd)
            R.append(response(aD, Efo, pho) / response(aS, Efo, pho))
        R = np.array(R)                                                 # [4, nd]
        rot = np.exp(-1j * np.angle(R[-1] - R[0]))                      # фаза Δ/Σ калибруется на каждой частоте
        ratio = np.real(R * rot)
        slope = np.array([np.polyfit(offs, ratio[:, k], 1) for k in range(nd)])   # [nd, 2]
        spread = (slope[:, 0].max() - slope[:, 0].min()) / abs(np.mean(slope[:, 0])) * 100
        null = -slope[:, 1] / slope[:, 0]
        print("  (%2d,%2d) | %5.2f                       | %6.1f                  | %6.1f         | %6.1f         | "
              "%6.1f                  | %5.1f см, %6.1f дБ     | %5.1f                   | %5.2f..%5.2f"
              % (th0, ph0, amp.max() - amp.min(), np.abs(dev).max(), gd.max() - gd.min(), w3, sl, w3c, slc, spread,
                 null.min(), null.max()))
        np.savez(Path(r"C:\WORK\viv\work") / ("uwb_%d_%d.npz" % (th0, ph0)), f=FD, H2=H2, r=r, p=pdb, pc=pdbc,
                 ideal_r=ideal_r, ideal_p=ideal_p, slope=slope)
