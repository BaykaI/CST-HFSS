# -*- coding: utf-8 -*-
"""Модель системы ФАР 8x8 на реальных блоках:
  Σ/Δ сравнивающее устройство (идеальные гибриды)
  -> 4 квадрантных делителя 1:16 из рассчитанных неравных H-тройников (Тейлор 25 дБ, отношения 5.25/1.45/3.34 дБ)
  -> 64 канала: переход -> аттенюатор Фарадея (m_a) -> фазовращатель Фарадея (m) -> переход -> ридж (C:\\WORK\\fps\\channel.py)
  -> решётка Вивальди (S 64x64 + диаграммы элементов на 14.25 ГГц).
Все отражения учтены: нагрузка каналов S_L = C11 + C12 S (I - C22 S)^-1 C21, делитель нагружен на S_L.
Управление: итерационно ставим m (фаза) и m_a (амплитуда), чтобы возбуждение портов излучателей
совпало с Тейлором 25 дБ и нужным наклоном фазы на F0; аттенюаторы только ослабляют.

  sysmodel2.py [ideal]   (ideal - делитель без ошибок: точные веса, согласован)"""
import json
import math
import os
import re
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

sys.path.insert(0, r"C:\WORK\fps")
sys.path.insert(0, r"C:\WORK\viv")
from channel import Channel, load
from taylor import taylor

N, D = 8, 11.505
F0 = 14.25
FR = np.array([13.5, 14.25, 15.0])
C0 = 299.792458
idx = np.arange(N * N)
ix, iy = idx % N, idx // N
xi = (ix - (N - 1) / 2) * D
yj = (iy - (N - 1) / 2) * D
quad = (ix >= N // 2).astype(int) + 2 * (iy >= N // 2).astype(int)
rx = (np.abs(ix - 3.5) - 0.5).astype(int)          # ранг от центра: 0 (у центра) .. 3 (край)
ry = (np.abs(iy - 3.5) - 0.5).astype(int)
Q = {"sum": np.array([1, 1, 1, 1]) / 2, "az": np.array([1, -1, 1, -1]) / 2, "el": np.array([1, 1, -1, -1]) / 2}

ARR = os.environ.get("ARR_TAG", "arr8eA")               # решётка: arr8eA (исходная ячейка) | arr8x (низкий кросс-пол)
S_all = np.load(r"C:\WORK\viv\work\%s_ff_S.npz" % ARR)
fS, SA_all = S_all["f"], S_all["S"]
kF = [int(np.argmin(abs(fS - q))) for q in FR]
SA = SA_all[kF]                                     # [3, 64, 64]
ff = np.load(r"C:\WORK\viv\work\%s_ff_ff.npz" % ARR)
th, ph, Et, Ep, cal = ff["theta"], ff["phi"], ff["Et"], ff["Ep"], float(ff["cal"])
u = np.sin(np.radians(th)) * np.cos(np.radians(ph))
v = np.sin(np.radians(th)) * np.sin(np.radians(ph))
SLLD = float(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("sll=")), 25))
w1 = np.array(taylor(N, SLLD, 4))
_p = (w1[4:] / w1[4:].max()) ** 2
RATIOS = (10 * np.log10((_p[0] + _p[1]) / (_p[2] + _p[3])), 10 * np.log10(_p[0] / _p[1]), 10 * np.log10(_p[2] / _p[3]))
TW = w1[ix] * w1[iy]
IDEAL = "ideal" in sys.argv[1:]
BAND = "band" in sys.argv[1:]
RETUNE = "retune" in sys.argv[1:]
NOATT = "noatt" in sys.argv[1:]
CPL = "cpl" in sys.argv[1:] or "cpl4" in sys.argv[1:]
TRIM = float(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("trim=")), 0))                     # аттенюаторы не трогаем (m_a = 0)                   # m и m_a перенастраиваются под каждую несущую
TTD = "ttd" in sys.argv[1:]                         # идеальные линии задержки между сравнивающим устройством и квадрантами
QDEL = np.zeros(4)                                  # задержки квадрантов как фаза на F0, рад
_arg = lambda key, d: float(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith(key + "=")), d))
TBITS = int(_arg("tbits", 0))                       # разрядность ЛЗ квадрантов (0 - идеальная непрерывная)
TLSB = math.radians(_arg("tlsb", 90))               # младший разряд ЛЗ как фаза на F0 (90° = λ0/4)
DLINE = _arg("dline", 1.0)                          # дисперсия линии: фаза ∝ 1 + DLINE·(f/F0 - 1)
QC = "qc" in sys.argv[1:] or any(a.startswith("qc=") for a in sys.argv[1:])
QC_PH = math.radians(_arg("qc", 90))                # qc[=фаза°]: компенсация квадратуры ответвителей делителя

# ------------------------------------------------------------------ каналы
ch = Channel(FR)
_mg = np.linspace(1, -1, 201)
_adv = np.unwrap(np.array([np.angle(ch.S(m, 0.0)[1, 1, 0]) for m in _mg]))
_adv = _adv - _adv[0]                               # опережение фазы относительно m=+1 на F0, растёт при m -> -1
if _adv[-1] < 0:
    _adv = -_adv
    ADV_SIGN = -1
else:
    ADV_SIGN = 1
_inv_m = PchipInterpolator(_adv, _mg)
_mag = np.linspace(0, 0.95, 96)
_att = -20 * np.log10(np.abs([ch.S(1.0, ma)[1, 1, 0] for ma in _mag]) / abs(ch.S(1.0, 0.0)[1, 1, 0]))
_inv_ma = PchipInterpolator(_att, _mag)
ADV_MAX = _adv[-1]
ATT_MAX = _att[-1]


def m_for(adv):
    return float(_inv_m(np.clip(np.mod(adv, 2 * np.pi), 0, ADV_MAX)))


def ma_for(att_db):
    return float(_inv_ma(np.clip(att_db, 0, ATT_MAX)))


ALPHA = float(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("alpha=")), 0))
_ref_ph = np.angle(ch.S(1.0, 0.0)[:, 1, 0])                  # фаза канала при m=+1 по частотам


def channels(m, ma):
    """Диагональные блоки каналов [3 частоты, 64] для C11, C21, C12, C22.
    alpha=a: (проверка идеи) управляемая часть фазы заменяется на опережение(F0)·(f/F0)^a."""
    C = np.array([ch.S(mi, ai) for mi, ai in zip(m, ma)])        # [64, 3, 2, 2]
    if ALPHA:
        for n in range(64):
            a1 = float(_advF[1](m[n]))
            for k in (0, 2):
                dph = ADV_SIGN * (a1 * (FR[k] / F0) ** ALPHA - float(_advF[k](m[n])))
                for (i, j) in ((1, 0), (0, 1)):
                    C[n, k, i, j] = C[n, k, i, j] * np.exp(1j * dph)
    return C[:, :, 0, 0].T, C[:, :, 1, 0].T, C[:, :, 0, 1].T, C[:, :, 1, 1].T


# ------------------------------------------------------------------ делитель
def tee(tag):
    """H-тройник: порты 1 вход, 2 - большая доля, 3 - меньшая. [3 частоты, 3, 3]."""
    _, S, pm = load(tag, FR)
    order = [pm.index((p, 1)) for p in (1, 2, 3)]
    S = S[:, order][:, :, order]
    if QC and tag[0] in "cr":
        # qc: постоянная (недисперсная) 90° секция на прямом плече ответвителя - выходы синфазны во всей полосе
        L = np.diag([1, np.exp(-1j * QC_PH), 1])
        S = np.einsum("ij,fjk,kl->fil", L, S, L)
    return S


def ideal_tee(r_db):
    p2 = 10 ** (r_db / 10) / (1 + 10 ** (r_db / 10))
    S = np.zeros((3, 3), complex)
    S[1, 0] = S[0, 1] = math.sqrt(p2)
    S[2, 0] = S[0, 2] = math.sqrt(1 - p2)
    return np.repeat(S[None], len(FR), 0)


def tree(TA, TB, TC):
    """1:4 дерево: вход -> TA -> (TB: ранги 0,1), (TC: ранги 2,3). -> Sнет [nf, 5, 5], порты: вход, ранг 0..3."""
    nf = TA.shape[0]
    S = np.zeros((nf, 5, 5), complex)
    for k in range(nf):
        # собрать как сеть из 3 тройников: 9 портов, внутренние пары (A2,B1), (A3,C1)
        big = np.zeros((9, 9), complex)
        for o, T in zip((0, 3, 6), (TA[k], TB[k], TC[k])):
            big[o:o + 3, o:o + 3] = T
        ext = [0, 4, 5, 7, 8]
        intl = [1, 3, 2, 6]
        G = np.zeros((9, 9))                         # матрица соединений: a_int = G b_int
        G[1, 3] = G[3, 1] = G[2, 6] = G[6, 2] = 1
        Gi = G[np.ix_(intl, intl)]
        See, Sei = big[np.ix_(ext, ext)], big[np.ix_(ext, intl)]
        Sie, Sii = big[np.ix_(intl, ext)], big[np.ix_(intl, intl)]
        S[k] = See + Sei @ Gi @ np.linalg.solve(np.eye(4) - Sii @ Gi, Sie)
    return S


def quadrant_divider(TA, TB, TC, TY=None):
    """1:16: X-дерево -> 4 Y-дерева. -> [nf, 17, 17]; порт 0 - вход, 1 + 4*rx + ry - выход (rx, ry)."""
    X = tree(TA, TB, TC)
    Y = tree(*TY) if TY is not None else tree(TA, TB, TC)      # дерево по y может быть из других ответвителей
    nf = X.shape[0]
    S = np.zeros((nf, 17, 17), complex)
    for k in range(nf):
        n = 5 + 4 * 5
        big = np.zeros((n, n), complex)
        big[:5, :5] = X[k]
        for c in range(4):
            big[5 + 5 * c:10 + 5 * c, 5 + 5 * c:10 + 5 * c] = Y[k]
        intl = [1, 2, 3, 4] + [5 + 5 * c for c in range(4)]
        ext = [0] + [5 + 5 * c + 1 + r for c in range(4) for r in range(4)]
        G = np.zeros((n, n))
        for c in range(4):
            G[1 + c, 5 + 5 * c] = G[5 + 5 * c, 1 + c] = 1
        Gi = G[np.ix_(intl, intl)]
        See, Sei = big[np.ix_(ext, ext)], big[np.ix_(ext, intl)]
        Sie, Sii = big[np.ix_(intl, ext)], big[np.ix_(intl, intl)]
        S[k] = See + Sei @ Gi @ np.linalg.solve(np.eye(len(intl)) - Sii @ Gi, Sie)
    return S


if IDEAL:
    TA, TB, TC = ideal_tee(RATIOS[0]), ideal_tee(RATIOS[1]), ideal_tee(RATIOS[2])
else:
    # cpl: развязанные шлейфные ответвители (порт 4 на согласованной нагрузке), иначе реактивные H-тройники
    _sfx = "4" if "cpl4" in sys.argv[1:] else ""               # cpl4: 4-шлейфные делительные ответвители
    # CPL_TAGS=rA4e,rB4d,rC4d - воздушные гребневые ответвители (fps/rcoupler.py)
    _ct = os.environ.get("CPL_TAGS", "").split(",") if os.environ.get("CPL_TAGS") else \
        ["cA%s" % _sfx, "cB%s" % _sfx, "cC%s" % _sfx]
    TA, TB, TC = (tee(_ct[0] + "_full"), tee(_ct[1] + "_full"), tee(_ct[2] + "_full")) if CPL \
        else (tee("dA_full"), tee("dB_full"), tee("dC_full"))
RIB = "rib" in sys.argv[1:]                         # дерево по y - мосты Риблета (rbA2/rbB/rbC_full)
TY = (tee("rbA2_full"), tee("rbB_full"), tee("rbC_full")) if RIB else None
QD = quadrant_divider(TA, TB, TC, TY)
nf = len(FR)
D_ii = np.zeros((nf, 4, 4), complex)
D_io = np.zeros((nf, 4, 64), complex)
D_oi = np.zeros((nf, 64, 4), complex)
D_oo = np.zeros((nf, 64, 64), complex)
for q in range(4):
    el = np.where(quad == q)[0]
    loc = 1 + 4 * rx[el] + ry[el]
    D_ii[:, q, q] = QD[:, 0, 0]
    D_io[:, q, el] = QD[:, 0, loc]
    D_oi[:, el, q] = QD[:, loc, 0]
    for a, pa in zip(el, loc):
        D_oo[:, a, el] = QD[:, pa, loc]


# Выравнивающие отрезки волновода 10x5 eps2.55 на выходах делителя: на F0 все выходы в фазе.
EQ = CPL and "eq" in sys.argv[1:]            # по умолчанию выключены: дисперсия отрезков вредит
if EQ:
    _beta = lambda fq: 2 * np.pi * fq / C0 * np.sqrt(2.55 - (C0 / (2 * 10.0 * fq)) ** 2)   # рад/мм
    _ph0 = np.angle(D_oi[1, np.arange(64), quad])
    _Lq = np.mod(_ph0 - _ph0.max(), -2 * np.pi) * 0
    _psi0 = np.mod(_ph0 - np.array([_ph0[quad == quad[n]].min() for n in range(64)]), 2 * np.pi)
    LEQ = _psi0 / _beta(F0)                                      # длина добавки, мм (дольше тем, кто опережает)
    for k in range(len(FR)):
        L = np.exp(-1j * _beta(FR[k]) * LEQ)
        D_oi[k] = L[:, None] * D_oi[k]
        D_io[k] = D_io[k] * L[None, :]
        D_oo[k] = L[:, None] * D_oo[k] * L[None, :]


# ---------------- сравнивающее устройство: 4 трёхдецибельных шлейфных моста cD + 90° отрезки + ЛЗ квадрантов
COMP = next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("comp=")), "")   # wg | ps | ideal


def comparator_S(fq, Hc, qdel, H0):
    """8-портовая S сравнивающего устройства на частоте fq. Порты: q0..q3 (к квадрантам), Σ, Δaz, Δel, ΔΔ.
    Hc - S моста (4x4, порты 1 вход A, 2 прямой A, 3 связанный B, 4 развязанный B) на fq; H0 - то же на F0."""
    # 90° отрезок: на F0 сводит в фазу входы 1 и 4 на выходе 2
    phi0 = np.mod(-(np.angle(H0[1, 0]) - np.angle(H0[1, 3])), 2 * np.pi)
    if COMP == "wg":
        beta = lambda x: np.sqrt(2.55 - (C0 / (2 * 10.0 * x)) ** 2) * x
        phi = phi0 * beta(fq) / beta(F0)
    elif COMP == "ps":
        phi = phi0 * (fq / F0) ** 1.1
    else:
        phi = phi0
    Lc = np.array([[0, np.exp(-1j * phi)], [np.exp(-1j * phi), 0]])
    if TBITS:
        qd = qdel - qdel.min()
        tph = qd * (1 + DLINE * (fq / F0 - 1))
    else:
        tph = qdel * fq / F0
    T = [np.array([[0, np.exp(1j * p)], [np.exp(1j * p), 0]]) for p in tph]
    comps = [Hc, Hc, Hc, Hc, Lc, Lc, Lc, Lc] + T          # H1..H4, L1..L4, T0..T3
    sizes = [4] * 4 + [2] * 8
    off = np.cumsum([0] + sizes)
    n = off[-1]
    Sb = np.zeros((n, n), complex)
    for c, s, o in zip(comps, sizes, off):
        Sb[o:o + s, o:o + s] = c
    P = lambda c, p: off[c] + p - 1                        # компонент c, порт p (с 1)
    H1, H2, H3, H4, L1, L2, L3, L4, T0, T1, T2, T3 = range(12)
    ext = [P(T0, 1), P(T1, 1), P(T2, 1), P(T3, 1), P(H3, 2), P(H4, 2), P(H3, 3), P(H4, 3)]
    pairs = [(P(T0, 2), P(H1, 1)), (P(T1, 2), P(L1, 1)), (P(L1, 2), P(H1, 4)),
             (P(T2, 2), P(H2, 1)), (P(T3, 2), P(L2, 1)), (P(L2, 2), P(H2, 4)),
             (P(H1, 2), P(H3, 1)), (P(H2, 2), P(L3, 1)), (P(L3, 2), P(H3, 4)),
             (P(H1, 3), P(H4, 1)), (P(H2, 3), P(L4, 1)), (P(L4, 2), P(H4, 4))]
    intl = [i for pr in pairs for i in pr]
    G = np.zeros((len(intl), len(intl)))
    for a_, b_ in pairs:
        G[intl.index(a_), intl.index(b_)] = G[intl.index(b_), intl.index(a_)] = 1
    See, Sei = Sb[np.ix_(ext, ext)], Sb[np.ix_(ext, intl)]
    Sie, Sii = Sb[np.ix_(intl, ext)], Sb[np.ix_(intl, intl)]
    return See + Sei @ G @ np.linalg.solve(np.eye(len(intl)) - Sii @ G, Sie)


if COMP:
    _, _Hd, _pm = load("cD4b_full" if "hyb=4" in sys.argv[1:] else "cD_full", FR)
    _ord = [_pm.index((p, 1)) for p in (1, 2, 3, 4)]
    HCD = _Hd[:, _ord][:, :, _ord]                         # [3 частоты, 4, 4]
    if "hyb=ideal" in sys.argv[1:]:                        # идеальный 90° мост: -3 дБ, квадратура точно, согласован
        _hi = np.array([[0, -1j, -1, 0], [-1j, 0, 0, -1], [-1, 0, 0, -1j], [0, -1, -1j, 0]]) / np.sqrt(2)
        HCD = np.repeat(_hi[None], len(FR), 0)
    _k0 = int(np.argmin(abs(FR - F0)))


def _cport(a_q):
    for i, key in enumerate(("sum", "az", "el")):
        if np.allclose(a_q, Q[key]):
            return 4 + i
    return 4


def network(m, ma, a_q, k):
    """Волны на частоте k: a_A (порты излучателей), b_q (отражение в квадрантные входы), a_ch (входы каналов)."""
    c11, c21, c12, c22 = [x[k] for x in channels(m, ma)]
    S = SA[k]
    Xa = np.linalg.solve(np.eye(64) - c22[:, None] * S, np.diag(c21))     # (I - C22 S)^-1 C21
    S_L = np.diag(c11) + (c12[:, None] * S) @ Xa
    if COMP:
        # квадранты + каналы + решётка как нагрузка сравнивающего устройства (все переотражения)
        M = np.linalg.solve(np.eye(64) - D_oo[k] @ S_L, D_oi[k])
        S_Q = D_ii[k] + D_io[k] @ S_L @ M                                   # 4x4 со стороны входов квадрантов
        Cm = comparator_S(FR[k], HCD[k], QDEL, HCD[_k0])
        pe = _cport(a_q)
        Cqq, Cqx = Cm[:4, :4], Cm[:4, pe]
        a_q = np.linalg.solve(np.eye(4) - Cqq @ S_Q, Cqx)
        gam = Cm[pe, pe] + Cm[pe, :4] @ S_Q @ a_q
        a_ch = M @ a_q
        return Xa @ a_ch, np.full(4, gam * 0.5), a_ch, S_L
    if TBITS:
        qd = QDEL - QDEL.min()
        a_q = a_q * np.exp(1j * qd * (1 + DLINE * (FR[k] / F0 - 1)))
    else:
        a_q = a_q * np.exp(1j * QDEL * FR[k] / F0)
    a_ch = np.linalg.solve(np.eye(64) - D_oo[k] @ S_L, D_oi[k] @ a_q)
    a_A = Xa @ a_ch
    b_q = D_ii[k] @ a_q + D_io[k] @ (S_L @ a_ch)
    return a_A, b_q, a_ch, S_L


def m_for_k(adv, k, wrap=True):
    """m по опережению на частоте FR[k] (таблицы _advF)."""
    a = np.mod(adv, 2 * np.pi) if wrap else adv
    return float(_inv_k[k](np.clip(a, 0, _amax_k[k])))


def steer(th0, ph0, iters=8, k=1):
    kk = 2 * math.pi * FR[k] / C0
    uu = math.sin(math.radians(th0)) * math.cos(math.radians(ph0))
    vv = math.sin(math.radians(th0)) * math.sin(math.radians(ph0))
    t = -kk * (xi * uu + yj * vv)
    target = TW * np.exp(1j * t) * EXTRA.get((th0, ph0), 1)   # EXTRA: поправки синтеза (synth.py)
    global QDEL
    if TTD:
        tq = np.array([t[quad == q].min() for q in range(4)])   # задержка квадранта = опорная фаза
        QDEL = tq.copy()
        adv = t - tq[quad]                            # опережение внутри квадранта без перескока
        m = np.array([m_for_k(a, k, False) for a in adv])
    else:
        QDEL = np.zeros(4)
        adv = np.mod(t - t[0], 2 * np.pi)
        m = np.array([m_for_k(a, k) for a in adv])
    ma = np.zeros(64)
    att = np.zeros(64)
    for _ in range(iters):
        a_A, _, _, _ = network(m, ma, Q["sum"], k)
        r = a_A / target
        err = np.angle(r)
        err -= np.angle(np.mean(np.exp(1j * err)))
        if TTD:
            adv = adv - ADV_SIGN * err
            for q in range(4):                        # минимум квадранта -> 0, сдвиг уходит в задержку квадранта
                sel = quad == q
                s = adv[sel].min()
                adv[sel] -= s
                QDEL[q] += ADV_SIGN * s
            if TBITS:
                # задержка квантуется вниз до разряда, остаток уходит в фазовращатели квадранта
                qrel = QDEL - QDEL.min()
                qq = np.minimum(np.floor(qrel / TLSB + 1e-9) * TLSB, (2 ** TBITS - 1) * TLSB)
                res = qrel - qq
                for q in range(4):
                    adv[quad == q] += ADV_SIGN * res[q]
                QDEL = QDEL.min() + qq
            adv = np.where(adv > _amax_k[k], adv - 2 * np.pi, adv)   # крайний случай - перескок
            m = np.array([m_for_k(a, k, False) for a in adv])
        else:
            adv = np.mod(adv - ADV_SIGN * err, 2 * np.pi)
            m = np.array([m_for_k(a, k) for a in adv])
        # амплитуда: ослабляем сильные до уровня самого слабого (с запасом 0.3 дБ на подстройку)
        lvl = 20 * np.log10(np.abs(r))
        d = lvl - np.median(lvl)
        if TRIM > 0:
            # мёртвая зона ±TRIM: режем только тех, кто сильнее медианы больше чем на TRIM
            att = np.clip(att + 0.7 * np.where(d > TRIM, d - TRIM, np.where(d < -TRIM, d + TRIM, 0)), 0, None)
        else:
            att = att + 0.7 * d                           # от медианы, с демпфированием
            att = np.clip(att - att.min(), 0, None)       # хотя бы один аттенюатор на нуле - нет дрейфа вниз
        ma = np.zeros(64) if NOATT else np.array([ma_for(x) for x in att])
    return m, ma, uu, vv, t


EXTRA = {}                                          # {(θ, φ): множители к цели луча}
_advF = []
for _k in range(3):
    _a = np.unwrap(np.array([np.angle(ch.S(m, 0.0)[_k, 1, 0]) for m in _mg]))
    _advF.append(PchipInterpolator(_mg[::-1], (ADV_SIGN * (_a - _a[0]))[::-1]))


_inv_k = []
_amax_k = []
for _k in range(3):
    _v = np.array([float(_advF[_k](mi)) for mi in _mg])
    _inv_k.append(PchipInterpolator(_v, _mg))
    _amax_k.append(_v[-1])


def band_choose(m, t):
    """Для каждого элемента выбрать эквивалентное состояние (опережение ± 2π в пределах диапазона),
    минимизируя среднеквадратичную ошибку фазы на 13.5 и 15 ГГц относительно линии задержки t·f/F0."""
    adv0 = np.array([float(_advF[1](mi)) for mi in m])
    cands = []
    for a in adv0:
        c = [a]
        for s in (-2 * np.pi, 2 * np.pi):
            if 0 <= a + s <= ADV_MAX:
                c.append(a + s)
        cands.append(c)
    choice = [c[0] for c in cands]
    for _ in range(3):
        for n in range(64):
            best, bc = None, None
            for c in cands[n]:
                trial = list(choice)
                trial[n] = c
                mm = np.array([m_for_exact(x) for x in trial])
                cost = 0.0
                for k in (0, 2):
                    e = np.array([float(_advF[k](mi)) for mi in mm]) - (t - t[0]) * FR[k] / F0
                    e = np.angle(np.exp(1j * (e - np.angle(np.mean(np.exp(1j * e))))))
                    cost += (e ** 2 * TW).sum()
                if best is None or cost < best:
                    best, bc = cost, c
            choice[n] = bc
    return np.array([m_for_exact(x) for x in choice])


def m_for_exact(adv):
    return float(_inv_m(np.clip(adv, 0, ADV_MAX)))


def gain(aA):
    return cal * (abs(aA @ Et) ** 2 + abs(aA @ Ep) ** 2)


def sll(G, DU=0.312):
    i = np.argmax(G)
    main = (abs(u - u[i]) < DU) & (abs(v - v[i]) < DU)
    return 10 * np.log10(G[i]), 10 * np.log10(G[~main].max() / G[i]), th[i], ph[i]


# диаграммы элементов на краях полосы (если посчитаны): arr8eA_ffe_ff13.5.npz / _ff15.npz
EDGE = {}
for _k, _fq in ((0, 13.5), (2, 15.0)):
    _p = Path(r"C:\WORK\viv\work\%s_ffe_ff%g.npz" % (ARR, _fq))
    if _p.exists() and "approx" not in sys.argv[1:]:
        _d = np.load(_p)
        EDGE[_k] = (_d["Et"], _d["Ep"], float(_d["cal"]))


def af_pattern(aA, k):
    """Диаграмма на частоте FR[k]: настоящие диаграммы элементов, если есть; иначе - поле 14.25 ГГц
    с фазовым набегом на FR[k] (приближение)."""
    if k in EDGE:
        e1, e2, cc = EDGE[k]
        return cc * (abs(aA @ e1) ** 2 + abs(aA @ e2) ** 2)
    s = FR[k] / F0
    ph_corr = np.exp(1j * 2 * math.pi * FR[k] / C0 * (np.outer(xi, u) + np.outer(yj, v)) * (1 - 1 / s))
    E1 = (aA[:, None] * ph_corr * Et).sum(0)
    E2 = (aA[:, None] * ph_corr * Ep).sum(0)
    return cal * (abs(E1) ** 2 + abs(E2) ** 2)


if __name__ == "__main__":
    print("Тейлор %g дБ, деления %.2f / %.2f / %.2f дБ" % (SLLD, *RATIOS))
    print("Диаграммы на краях полосы:", "рассчитанные" if EDGE else "приближение по 14.25")
    print("Делитель:", "идеальный" if IDEAL else ("шлейфные ответвители с нагрузкой" if CPL else "рассчитанные H-тройники"),
          "| диапазон ФВ на 14.25: %.0f°, аттенюатора: %.1f дБ" % (math.degrees(ADV_MAX), ATT_MAX))
    rep = {}
    for th0, ph0 in ((0, 0), (30, 0), (30, 90), (30, 45)):
        if not RETUNE:
            m, ma, uu, vv, t = steer(th0, ph0)
            if BAND:
                m = band_choose(m, t)
        line = []
        for k in range(3):
            if RETUNE:
                m, ma, uu, vv, t = steer(th0, ph0, k=k)
            a_A, b_q, a_ch, _ = network(m, ma, Q["sum"], k)
            G = gain(a_A) if k == 1 else af_pattern(a_A, k)
            g, s, tpk, ppk = sll(G)
            gam_in = abs(b_q[0] / Q["sum"][0])
            nulls = []
            for key in ("az", "el"):
                aAd, _, _, _ = network(m, ma, Q[key], k)
                Gd = gain(aAd) if k == 1 else af_pattern(aAd, k)
                j0 = np.argmax(G)
                nulls.append(10 * np.log10(Gd[j0] / Gd.max()))
            line.append(dict(f=FR[k], G=g, SLL=s, th=float(tpk), ph=float(ppk), Gin=float(20 * np.log10(gam_in + 1e-12)),
                             naz=nulls[0], nel=nulls[1]))
        amp_err = 20 * np.log10(np.abs(network(m, ma, Q["sum"], 1)[0] / TW))
        amp_err -= np.median(amp_err)
        rep["%d,%d" % (th0, ph0)] = dict(res=line, m=m.tolist(), ma=ma.tolist())
        print("\nЛуч (%d, %d): остаточная ошибка амплитуды на 14.25 σ = %.2f дБ, m_a макс = %.2f"
              % (th0, ph0, amp_err.std(), ma.max()))
        print("  f, ГГц | G, дБи | УБЛ, дБ | θ, φ пика  | |Γ| Σ-входа квадр., дБ | нуль Δаз / Δум, дБ")
        for r in line:
            print("  %5.2f  | %6.2f | %6.1f  | %4.1f, %4.0f | %6.1f                 | %6.1f / %6.1f"
                  % (r["f"], r["G"], r["SLL"], r["th"], r["ph"], r["Gin"], r["naz"], r["nel"]))
    Path(r"C:\WORK\viv\work").mkdir(exist_ok=True)
    (Path(r"C:\WORK\viv\work") / ("sysmodel2_t%g%s%s.json" % (SLLD, "_ideal" if IDEAL else "", ("_band" if BAND else "") + ("_ttd" if TTD else "") + ("_retune" if RETUNE else "") + ("_noatt" if NOATT else "") + ("_trim%g" % TRIM if TRIM else "") + ("_cpl" if CPL else "") + ("_eq" if EQ else "") + ("_rib" if RIB else "") + ("_a%g" % ALPHA if ALPHA else "") + ("_tb%d_d%g" % (TBITS, DLINE) if TBITS else "")))).write_text(
        json.dumps(rep, ensure_ascii=False), encoding="utf-8")
