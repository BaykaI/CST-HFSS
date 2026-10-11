# -*- coding: utf-8 -*-
"""Модель системы ФАР 8x8: моноимпульсный делитель -> управляемый аттенюатор ->
ферритовый фазовращатель -> решётка Вивальди (S-матрица 64x64 + диаграммы элементов).

Фазовращатель - пока двойной тороид из комплекта (C:\\WORK\\fps\\kit2, cascade.PhaseShifter),
потом заменяется на фазовращатель Фарадея в том же формате.

Сеть (волны, нормировка на порты):
  a_src  - волна на входе канала n (выход делителя, после аттенюатора: a_src = alpha_n * d_n * Q)
  a_A    = (I - D22 S)^-1 D21 a_src          падающие волны на портах излучателей
  b_src  = D11 a_src + D12 S a_A             отражённые волны назад в тракт
Делитель: 4 квадранта 4x4 (веса d_n внутри квадранта, сумма |d|^2 = 1), сравнивающее
устройство из идеальных гибридов: Sigma = (1,1,1,1)/2, D_az = (1,-1,1,-1)/2 (лево/право по X),
D_el = (1,1,-1,-1)/2 (низ/верх по Y).
Передача считается для суммы; для приёма (взаимная сеть) разностные диаграммы - та же сумма
с весами Q_az / Q_el. Двойной тороид невзаимный - для приёма это приближение заглушки.
"""
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, r"C:\WORK\fps\kit2\ferrite_ps_kit\scripts")
sys.path.insert(0, r"C:\WORK\viv")
from cascade import PhaseShifter
from taylor import taylor

N, D = 8, 11.505
F0 = 14.25
C0 = 299.792458
idx = np.arange(N * N)
ix, iy = idx % N, idx // N
xi = (ix - (N - 1) / 2) * D
yj = (iy - (N - 1) / 2) * D
quad = (ix >= N // 2).astype(int) + 2 * (iy >= N // 2).astype(int)   # 0: лево-низ, 1: право-низ, 2: лево-верх, 3: право-верх
Q = {"sum": np.array([1, 1, 1, 1]) / 2, "az": np.array([1, -1, 1, -1]) / 2, "el": np.array([1, 1, -1, -1]) / 2}

S_all = np.load(r"C:\WORK\viv\work\arr8eA_ff_S.npz")
fS, SA = S_all["f"], S_all["S"]
ff = np.load(r"C:\WORK\viv\work\arr8eA_ff_ff.npz")
th, ph, Et, Ep, cal = ff["theta"], ff["phi"], ff["Et"], ff["Ep"], float(ff["cal"])
u = np.sin(np.radians(th)) * np.cos(np.radians(ph))
v = np.sin(np.radians(th)) * np.sin(np.radians(ph))
k0i = int(np.argmin(abs(fS - F0)))
ps = PhaseShifter()


def taper_weights(sll=25, nb=4):
    w = np.array(taylor(N, sll, nb))
    return w[ix] * w[iy]


def divider(weights):
    """Веса делителя внутри квадрантов: пропорционально weights, сумма |d|^2 = 1 в каждом."""
    d = np.zeros(N * N)
    for q in range(4):
        m = quad == q
        d[m] = weights[m] / np.sqrt((weights[m] ** 2).sum())
    return d


def solve(m_levels, a_src, k):
    s11, s21, s12, s22 = [np.array(x) for x in zip(*[ps.sparams(mi, np.array([fS[k]])) for mi in m_levels])]
    s11, s21, s12, s22 = s11[:, 0], s21[:, 0], s12[:, 0], s22[:, 0]
    A = np.eye(N * N) - s22[:, None] * SA[k]
    aA = np.linalg.solve(A, s21 * a_src)
    b_src = s11 * a_src + s12 * (SA[k] @ aA)
    return aA, b_src


def steer(th0, ph0, a_src, iters=5):
    """Уровни m под луч (th0, ph0) с поправкой на связь и рассогласование (по сети на F0)."""
    k = 2 * math.pi * F0 / C0
    uu, vv = math.sin(math.radians(th0)) * math.cos(math.radians(ph0)), math.sin(math.radians(th0)) * math.sin(math.radians(ph0))
    t = -k * (xi * uu + yj * vv)
    adv = np.mod(t - t[0], 2 * np.pi)
    m = np.array([ps.m_for_advance(a) for a in adv])
    for _ in range(iters):
        aA, _ = solve(m, a_src, k0i)
        err = np.angle(aA * np.exp(-1j * t) / np.where(abs(a_src) > 0, a_src / abs(a_src), 1))
        err -= np.angle(np.mean(np.exp(1j * err)))
        adv = np.mod(adv - err, 2 * np.pi)
        m = np.array([ps.m_for_advance(a) for a in adv])
    return m, uu, vv


def gain(aA, p_in):
    E1 = aA @ Et
    E2 = aA @ Ep
    return cal * (abs(E1) ** 2 + abs(E2) ** 2) / p_in


def sll_sum(G, DU=0.312):
    i = np.argmax(G)
    main = (abs(u - u[i]) < DU) & (abs(v - v[i]) < DU)
    return 10 * np.log10(G[i]), 10 * np.log10(G[~main].max() / G[i]), th[i], ph[i]


def run(label, weights_div, alpha, beams=((0, 0), (30, 0), (30, 90), (30, 45))):
    d = divider(weights_div)
    print("\n" + label)
    print("  луч      | Σ: G, дБи  УБЛ, дБ | потери в аттенюаторах, дБ | КСВН на входах каналов (макс.) | Δаз: нуль, дБ  Δум: нуль, дБ")
    for th0, ph0 in beams:
        a_sum = alpha * d * Q["sum"][quad] * 2 / 2           # квадрант получает 1/2 по полю от Σ-входа
        m, uu, vv = steer(th0, ph0, a_sum)
        p_in = 1.0                                           # мощность на входе Σ (единичная волна)
        aA, b = solve(m, a_sum, k0i)
        G = gain(aA, p_in)
        g, s, tpk, ppk = sll_sum(G)
        att_loss = 10 * np.log10((abs(a_sum) ** 2).sum() / (abs(d * Q["sum"][quad]) ** 2).sum())
        gam = abs(b) / np.maximum(abs(a_sum), 1e-9)
        vs = ((1 + gam) / (1 - np.clip(gam, 0, .999))).max()
        nulls = []
        for key in ("az", "el"):
            a_d = alpha * d * Q[key][quad]
            aAd, _ = solve(m, a_d, k0i)
            Gd = gain(aAd, 1.0)
            j0 = np.argmin((u - uu) ** 2 + (v - vv) ** 2)    # направление луча
            nulls.append(10 * np.log10(Gd[j0] / Gd.max()))
        print("  (%2d,%2d)  |  %5.1f  %6.1f     | %6.2f                    | %.2f                           | %6.1f        %6.1f"
              % (th0, ph0, g, s, att_loss, vs, nulls[0], nulls[1]))


if __name__ == "__main__":
    tw = taper_weights(25, 4)
    run("Вариант 1: делитель с весами Тейлора 25 дБ, аттенюаторы на 0 дБ (только подстройка)",
        tw, np.ones(N * N))
    run("Вариант 2: равный делитель, Тейлор 25 дБ целиком аттенюаторами",
        np.ones(N * N), tw / tw.max())
