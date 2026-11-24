# -*- coding: utf-8 -*-
"""Независимая сборка схемы: элемент (S из CST) + два кольцевых делителя 180° с нагрузками на суммарных входах + мост 90°
(стандартные матрицы из учебника), решение общей системы волн. Сравнение с post.analyze: e, свой, утечка, sig, КЭ.
chk_bridge.py tag [tag ...]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post

r2 = np.sqrt(2)
# Мост 90° (шлейфовый): порты 1 вход, 2 и 3 выходы, 4 развязанный
Q = (-1 / r2) * np.array([[0, 1j, 1, 0], [1j, 0, 0, 1], [1, 0, 0, 1j], [0, 1, 1j, 0]])
# Кольцо 180°: порт 1 сумма, 2 и 3 выходы, 4 разность
RR = (-1j / r2) * np.array([[0, 1, 1, 0], [1, 0, 0, -1], [1, 0, 0, 1], [0, -1, 1, 0]])


def solve_network(blocks, conns, ext, a_ext):
    """blocks: список матриц S; глобальная нумерация портов подряд. conns: пары соединённых портов.
    ext: список внешних портов; a_ext: падающие на них волны. Возвращает b (исходящие волны всех портов)."""
    N = sum(b.shape[0] for b in blocks)
    S = np.zeros((N, N), complex)
    k = 0
    for b in blocks:
        m = b.shape[0]
        S[k:k + m, k:k + m] = b
        k += m
    G = np.zeros((N, N))
    for p, q in conns:
        G[p, q] = 1; G[q, p] = 1          # a_p = b_q, a_q = b_p
    src = np.zeros(N, complex)
    for p, v in zip(ext, a_ext):
        src[p] = v
    b = np.linalg.solve(np.eye(N) - S @ G, S @ src)
    return b


def run4(Sel, Tel, which):
    """4 порта: блоки [элемент 0..3][кольцо A 4..7][кольцо B 8..11][мост 12..15].
    Кольцо: +0 сумма, +1 выход, +2 выход, +3 разность. Мост: +0 вход1, +1 выход, +2 выход, +3 вход2 (развязанный)."""
    blocks = [Sel, RR, RR, Q]
    conns = [(5, 1), (6, 0),          # кольцо A: выход 2 (знак -) на порт 2 элемента, выход 3 (знак +) на порт 1
             (9, 3), (10, 2),         # кольцо B: на порты 4 и 3
             (13, 7), (14, 11)]       # мост: выход 2 -> разность A, выход 3 -> разность B
    ext = [12, 15, 4, 8]              # вход 1 моста, вход 2 моста, суммарные входы колец (нагрузки: a = 0)
    a_ext = [1, 0, 0, 0] if which == 1 else [0, 1, 0, 0]
    b = solve_network(blocks, conns, ext, a_ext)
    # волны, падающие на элемент = исходящие из выходов колец
    a_el = np.array([b[6], b[5], b[10], b[9]])
    own, leak = (b[12], b[15]) if which == 1 else (b[15], b[12])
    sig = abs(b[4]) ** 2 + abs(b[8]) ** 2
    Erad = Tel @ a_el                   # [TE, TM]
    return own, leak, sig, Erad, a_el


def run2(Sel, Tel, which):
    blocks = [Sel, Q]                  # элемент 0..1, мост 2..5
    conns = [(3, 0), (4, 1)]
    ext = [2, 5]
    a_ext = [1, 0] if which == 1 else [0, 1]
    b = solve_network(blocks, conns, ext, a_ext)
    a_el = np.array([b[3], b[4]])
    own, leak = (b[2], b[5]) if which == 1 else (b[5], b[2])
    return own, leak, 0.0, Tel @ a_el, a_el


for tag in sys.argv[1:]:
    z, m = post.load(tag)
    f = z["f"]; n = post.nports(z)
    S = np.array([[post.g(z, i + 1, j + 1) for j in range(n)] for i in range(n)]).transpose(2, 0, 1)
    T = np.array([[post.fl(z, mm, j + 1) for j in range(n)] for mm in (1, 2)]).transpose(2, 0, 1)   # [f, (TE, TM), порт]
    o, _ = post.analyze(tag)
    idx = np.arange(0, len(f), 25)
    w = dict(e=0, own=0, leak=0, sig=0, ke=0, ar=0)
    which_is_R = None
    for i in idx:
        res = {}
        for which in (1, 2):
            own, leak, sig, Erad, a_el = (run4 if n == 4 else run2)(S[i], T[i], which)
            e = np.sqrt(abs(own) ** 2 + abs(leak) ** 2 + sig)
            Ep, Et = Erad[0], Erad[1]                # TE -> Eφ, TM -> Eθ
            # эллипс поляризации напрямую: полуоси через инварианты
            p = abs(Et) ** 2 + abs(Ep) ** 2
            q = abs(Et ** 2 + Ep ** 2)
            major, minor = np.sqrt((p + q) / 2), np.sqrt(max(p - q, 0) / 2)
            ke = minor / major
            # направление вращения: знак Im(Eθ* Eφ): для e^{jωt} и (θ, φ, r) правой тройки  Im(Eθ* Eφ) < 0 -> правая (RHCP)
            sense = "R" if np.imag(np.conj(Et) * Ep) < 0 else "L"
            res[which] = dict(own=own, leak=leak, sig=sig, e=e, ke=ke, sense=sense, p=p, a=a_el)
        # сопоставление входов моста с R/L из post по направлению вращения
        for which in (1, 2):
            d = res[which]
            nm = ("R" if o["sR"] == -1 else "L") if which == 1 else ("L" if o["sR"] == -1 else "R")
            w["e"] = max(w["e"], abs(d["e"] - o["e" + nm][i]))
            w["own"] = max(w["own"], abs(abs(d["own"]) - abs(o["g" + nm][i])))
            w["leak"] = max(w["leak"], abs(abs(d["leak"]) - abs(o["iso" + nm][i])))
            w["sig"] = max(w["sig"], abs(d["sig"] - o["sig" + nm][i]))
            w["ke"] = max(w["ke"], abs(d["ke"] - o["KE_" + nm][i]))
            # баланс: 1 - e^2 - излучено = потери
            w["ar"] = max(w["ar"], abs((1 - d["e"] ** 2 - d["p"]) - o["loss_" + nm][i]))
        if False:
            print("   !! на %.3f ГГц оба входа моста дают одно направление вращения (%s)" % (f[i], res[1]["sense"]))
    print("%-14s n=%d θ=%g φ=%g: макс. расхождение со схемной сборкой по %d частотам: e %.1e, |свой| %.1e, |утечка| %.1e, sig %.1e, КЭ %.1e, потери %.1e" % (
        tag, n, m["params"]["theta"], m["params"]["phi"], len(idx), w["e"], w["own"], w["leak"], w["sig"], w["ke"], w["ar"]))
