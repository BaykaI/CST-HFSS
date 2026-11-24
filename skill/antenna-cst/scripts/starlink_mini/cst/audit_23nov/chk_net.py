# -*- coding: utf-8 -*-
"""Независимая проверка post.net_s, post.embed, match.gin на численных примерах."""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post, match

rng = np.random.default_rng(7)
f = np.linspace(10.0, 15.5, 23)
Z0 = 50.0


def abcd_line(z0, th):
    return np.array([[np.cos(th), 1j * z0 * np.sin(th)], [1j * np.sin(th) / z0, np.cos(th)]])


def chain_src_to_load(net, fk):
    """ABCD от источника к нагрузке: секция 1 у нагрузки, последняя у источника."""
    M = np.eye(2, dtype=complex)
    for z0, thdeg in reversed(net):          # первая в произведении - у источника
        M = M @ abcd_line(z0, np.radians(thdeg) * fk / 12.6)
    return M


def s_from_abcd(M):
    A, B, C, D = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
    den = A + B / Z0 + C * Z0 + D
    return np.array([[(A + B / Z0 - C * Z0 - D) / den, 2 * (A * D - B * C) / den],
                     [2 / den, (-A + B / Z0 - C * Z0 + D) / den]])


print("=== 1. net_s против прямого перемножения матриц передачи и преобразования ABCD->S ===")
worst = 0
for trial in range(200):
    ns = rng.integers(1, 4)
    net = [(rng.uniform(25, 90), rng.uniform(5, 200)) for _ in range(ns)]
    n11, n21, n22 = post.net_s(net, f)
    for k, fk in enumerate(f):
        S = s_from_abcd(chain_src_to_load(net, fk))
        worst = max(worst, abs(S[0, 0] - n11[k]), abs(S[1, 0] - n21[k]), abs(S[0, 1] - n21[k]), abs(S[1, 1] - n22[k]))
        # без потерь: унитарность
        worst = max(worst, abs(abs(n11[k]) ** 2 + abs(n21[k]) ** 2 - 1))
print("  макс. расхождение (вкл. унитарность): %.2e" % worst)

print("=== 2. match.gin против: (а) Zin через ABCD, (б) n11 + n21^2 G/(1 - n22 G) из post.net_s ===")
w_a = w_b = 0
for trial in range(200):
    ns = int(rng.integers(1, 4))
    x = []
    for _ in range(ns):
        x += [rng.uniform(25, 90), rng.uniform(5, 200)]
    net = [(x[2 * k], x[2 * k + 1]) for k in range(ns)]
    G = 0.9 * rng.uniform(0, 1, len(f)) * np.exp(1j * rng.uniform(0, 2 * np.pi, len(f)))
    zl = Z0 * (1 + G) / (1 - G)
    g1 = match.gin(x, f, zl, ns)
    n11, n21, n22 = post.net_s(net, f)
    g3 = n11 + n21 ** 2 * G / (1 - n22 * G)
    for k, fk in enumerate(f):
        M = chain_src_to_load(net, fk)
        zin = (M[0, 0] * zl[k] + M[0, 1]) / (M[1, 0] * zl[k] + M[1, 1])
        w_a = max(w_a, abs((zin - Z0) / (zin + Z0) - g1[k]))
    w_b = max(w_b, np.abs(g1 - g3).max())
print("  (а) %.2e   (б) %.2e" % (w_a, w_b))

print("=== 2a. Порядок секций: gin с переставленными секциями должен отличаться ===")
x = [70.0, 60.0, 35.0, 120.0]
G = 0.5 * np.exp(1j * 1.0) * np.ones_like(f)
zl = Z0 * (1 + G) / (1 - G)
g_fw = match.gin(x, f, zl, 2)
g_rev = match.gin([x[2], x[3], x[0], x[1]], f, zl, 2)
n11, n21, n22 = post.net_s([(x[0], x[1]), (x[2], x[3])], f)
g_ns = n11 + n21 ** 2 * G / (1 - n22 * G)
print("  |gin - net_s(тот же порядок)| = %.2e ; |gin - gin(обратный порядок)| = %.3f" % (
    np.abs(g_fw - g_ns).max(), np.abs(g_fw - g_rev).max()))

print("=== 3. embed для N портов против расчёта через матрицы Z и ABCD (независимо) ===")
wS = wT = wE = 0
for trial in range(60):
    n = int(rng.choice([2, 4]))
    ns = int(rng.integers(1, 4))
    net = [(rng.uniform(25, 90), rng.uniform(5, 200)) for _ in range(ns)]
    # случайная пассивная (не обязательно взаимная) расширенная матрица [S;T] (n+2 выходов, n входов)
    Sf = np.zeros((len(f), n, n), complex)
    Tf = np.zeros((len(f), 2, n), complex)
    for k in range(len(f)):
        Q, _ = np.linalg.qr(rng.normal(size=(n + 3, n + 3)) + 1j * rng.normal(size=(n + 3, n + 3)))
        Sf[k] = Q[:n, :n]
        Tf[k] = Q[n:n + 2, :n]
    S_list = [[Sf[:, i, j] for j in range(n)] for i in range(n)]
    T_list = [[Tf[:, m, j] for j in range(n)] for m in range(2)]
    S2, T2 = post.embed(S_list, T_list, net, f)
    for k, fk in enumerate(f):
        M = chain_src_to_load(net, fk)
        A, B, C, D = M[0, 0], M[0, 1], M[1, 0], M[1, 1]
        I = np.eye(n)
        Z = Z0 * (I + Sf[k]) @ np.linalg.inv(I - Sf[k])
        Zp = (A * Z + B * I) @ np.linalg.inv(C * Z + D * I)
        Sp = (Zp - Z0 * I) @ np.linalg.inv(Zp + Z0 * I)
        Tp = Tf[k] @ (Z + Z0 * I) @ np.linalg.inv((A * Z + B * I) + Z0 * (C * Z + D * I))
        Se = np.array([[S2[i][j][k] for j in range(n)] for i in range(n)])
        Te = np.array([[T2[m][j][k] for j in range(n)] for m in range(2)])
        wS = max(wS, np.abs(Sp - Se).max())
        wT = max(wT, np.abs(Tp - Te).max())
        # баланс: потери после цепи = a_ant^H (I - S^H S - T^H T) a_ant >= 0
        a1 = rng.normal(size=n) + 1j * rng.normal(size=n)
        a1 /= np.linalg.norm(a1)
        n11, n21, n22 = post.net_s(net, np.array([fk]))
        a_ant = np.linalg.inv(I - n22[0] * Sf[k]) @ a1 * n21[0]
        loss_ant = np.real(a_ant.conj() @ (I - Sf[k].conj().T @ Sf[k] - Tf[k].conj().T @ Tf[k]) @ a_ant)
        loss_emb = 1 - np.linalg.norm(Se @ a1) ** 2 - np.linalg.norm(Te @ a1) ** 2
        wE = max(wE, abs(loss_ant - loss_emb))
print("  S': %.2e   T': %.2e   баланс мощности (потери антенны до/после): %.2e" % (wS, wT, wE))

print("=== 4. Проверка net_s на частном случае: четвертьволновый трансформатор 50->100 Ом на 12,6 ГГц ===")
net = [(np.sqrt(50 * 100.0), 90.0)]
n11, n21, n22 = post.net_s(net, np.array([12.6]))
G = (100 - 50) / (100 + 50)
print("  Г_вх = %.3e (ожидается 0)" % abs(n11[0] + n21[0] ** 2 * G / (1 - n22[0] * G)))
print("  gin: %.3e" % abs(match.gin([np.sqrt(5000.0), 90.0], np.array([12.6]), np.array([100.0 + 0j]), 1)[0]))
