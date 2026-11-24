# -*- coding: utf-8 -*-
"""Сквозная независимая проверка post.analyze(tag, net): элемент (S, T из CST) + 4 одинаковые цепи (S цепи получены
отдельно: волновой расчёт каскада через T-матрицы рассеяния с переходами импедансов, без ABCD) + два кольца 180°
+ мост 90°. Общая система уравнений для волн. Сравнение e, |свой|, |утечка|, sig, КЭ, потери.
chk_full.py tag best.json"""
import os, sys, json
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))
import post

r2 = np.sqrt(2)
Q = (-1 / r2) * np.array([[0, 1j, 1, 0], [1j, 0, 0, 1], [1, 0, 0, 1j], [0, 1, 1j, 0]])
RR = (-1j / r2) * np.array([[0, 1, 1, 0], [1, 0, 0, -1], [1, 0, 0, 1], [0, -1, 1, 0]])


def net_S_waves(net, fk, Z0=50.0, F0=12.6):
    """S цепи методом многократных отражений в виде системы уравнений для волн в каждой секции.
    net от нагрузки к источнику. Порт 0 - источник, порт 1 - нагрузка. Независимо от ABCD:
    в секции i волны вперёд/назад с волновым сопротивлением z_i; на стыках непрерывны V и I."""
    secs = list(reversed(net))                 # от источника к нагрузке
    n = len(secs)
    # неизвестные: b0 (отражённая в источник), [Fi, Bi] на левом краю каждой секции, b1 (прошедшая в нагрузку)
    # возбуждение: a0 (падающая от источника) либо a1 (падающая со стороны нагрузки)
    S = np.zeros((2, 2), complex)
    for exc in (0, 1):
        N = 2 + 2 * n
        Amat = np.zeros((N, N), complex); rhs = np.zeros(N, complex)
        a0, a1 = (1.0, 0.0) if exc == 0 else (0.0, 1.0)
        # индексы: 0 -> b0; 1+2i -> Fi; 2+2i -> Bi; N-1 -> b1
        row = 0
        # стык источник (Z0) - секция 0: V: a0 + b0 = (F0 + B0) * sqrt(z0/Z0)  (нормировка волн мощностью)
        def vcoef(z):
            return np.sqrt(z)                  # V = sqrt(z) (F + B), I = (F - B)/sqrt(z)
        z = secs[0][0]
        Amat[row, 0] = np.sqrt(Z0); Amat[row, 1] = -vcoef(z); Amat[row, 2] = -vcoef(z); rhs[row] = -np.sqrt(Z0) * a0; row += 1
        Amat[row, 0] = -1 / np.sqrt(Z0); Amat[row, 1] = -1 / vcoef(z); Amat[row, 2] = 1 / vcoef(z); rhs[row] = -a0 / np.sqrt(Z0); row += 1
        for i in range(n):
            zi, thi = secs[i]
            t = np.radians(thi) * fk / F0
            eF, eB = np.exp(-1j * t), np.exp(1j * t)        # волны на правом краю секции i
            if i < n - 1:
                zj = secs[i + 1][0]
                Amat[row, 1 + 2 * i] = vcoef(zi) * eF; Amat[row, 2 + 2 * i] = vcoef(zi) * eB
                Amat[row, 3 + 2 * i] = -vcoef(zj); Amat[row, 4 + 2 * i] = -vcoef(zj); row += 1
                Amat[row, 1 + 2 * i] = eF / vcoef(zi); Amat[row, 2 + 2 * i] = -eB / vcoef(zi)
                Amat[row, 3 + 2 * i] = -1 / vcoef(zj); Amat[row, 4 + 2 * i] = 1 / vcoef(zj); row += 1
            else:
                # стык секция n-1 - нагрузочная линия Z0: справа волна b1 (уходит) и a1 (приходит)
                Amat[row, 1 + 2 * i] = vcoef(zi) * eF; Amat[row, 2 + 2 * i] = vcoef(zi) * eB
                Amat[row, N - 1] = -np.sqrt(Z0); rhs[row] = np.sqrt(Z0) * a1; row += 1
                Amat[row, 1 + 2 * i] = eF / vcoef(zi); Amat[row, 2 + 2 * i] = -eB / vcoef(zi)
                Amat[row, N - 1] = -1 / np.sqrt(Z0); rhs[row] = -a1 / np.sqrt(Z0); row += 1
        x = np.linalg.solve(Amat, rhs)
        S[0, exc] = x[0]; S[1, exc] = x[N - 1]
    return S


def solve_network(blocks, conns, ext, a_ext):
    N = sum(b.shape[0] for b in blocks)
    S = np.zeros((N, N), complex)
    k = 0
    for b in blocks:
        m = b.shape[0]
        S[k:k + m, k:k + m] = b
        k += m
    G = np.zeros((N, N))
    for p, q in conns:
        G[p, q] = 1; G[q, p] = 1
    src = np.zeros(N, complex)
    for p, v in zip(ext, a_ext):
        src[p] = v
    return np.linalg.solve(np.eye(N) - S @ G, S @ src)


tag = sys.argv[1]
net = [tuple(x) for x in json.load(open(sys.argv[2], encoding="utf-8"))["net"]]
z, m = post.load(tag)
f = z["f"]
S = np.array([[post.g(z, i + 1, j + 1) for j in range(4)] for i in range(4)]).transpose(2, 0, 1)
T = np.array([[post.fl(z, mm, j + 1) for j in range(4)] for mm in (1, 2)]).transpose(2, 0, 1)
o, _ = post.analyze(tag, net=net)
w = dict(e=0, own=0, leak=0, sig=0, ke=0, loss=0, n=0)
idx = np.arange(0, len(f), 20)
for i in idx:
    NS = net_S_waves(net, f[i])
    n11, n21, n22 = post.net_s(net, np.array([f[i]]))
    w["n"] = max(w["n"], abs(NS[0, 0] - n11[0]), abs(NS[1, 0] - n21[0]), abs(NS[0, 1] - n21[0]), abs(NS[1, 1] - n22[0]))
    # блоки: элемент 0..3; цепи 4..11 (цепь k: 4+2k источник, 5+2k нагрузка); кольцо A 12..15; кольцо B 16..19; мост 20..23
    blocks = [S[i], NS, NS, NS, NS, RR, RR, Q]
    conns = [(5, 0), (7, 1), (9, 2), (11, 3),                 # нагрузочные стороны цепей на порты элемента 1..4
             (14, 4), (13, 6),                                # кольцо A: выход 3 (+) -> цепь порта 1, выход 2 (-) -> цепь порта 2
             (18, 8), (17, 10),                               # кольцо B -> цепи портов 3 и 4
             (21, 15), (22, 19)]                              # мост: выходы -> разностные входы колец
    for which, nm in ((1, "R"), (2, "L")):
        ext = [20, 23, 12, 16]
        b = solve_network(blocks, conns, ext, [1, 0, 0, 0] if which == 1 else [0, 1, 0, 0])
        own, leak = (b[20], b[23]) if which == 1 else (b[23], b[20])
        sig = abs(b[12]) ** 2 + abs(b[16]) ** 2
        a_el = np.array([b[5], b[7], b[9], b[11]])           # волны, выходящие из нагрузочных сторон цепей = падающие на элемент
        Erad = T[i] @ a_el
        Ep, Et = Erad[0], Erad[1]
        p = abs(Et) ** 2 + abs(Ep) ** 2
        q = abs(Et ** 2 + Ep ** 2)
        ke = np.sqrt(max(p - q, 0) / (p + q))
        e = np.sqrt(abs(own) ** 2 + abs(leak) ** 2 + sig)
        sense = "R" if np.imag(np.conj(Et) * Ep) < 0 else "L"
        if sense != nm and i == idx[0]:
            print("   вход моста 1 даёт вращение", sense)
        nm2 = sense
        w["e"] = max(w["e"], abs(e - o["e" + nm2][i])); w["own"] = max(w["own"], abs(abs(own) - abs(o["g" + nm2][i])))
        w["leak"] = max(w["leak"], abs(abs(leak) - abs(o["iso" + nm2][i]))); w["sig"] = max(w["sig"], abs(sig - o["sig" + nm2][i]))
        w["ke"] = max(w["ke"], abs(ke - o["KE_" + nm2][i])); w["loss"] = max(w["loss"], abs((1 - e ** 2 - p) - o["loss_" + nm2][i]))
print("%s θ=%g φ=%g, цепь %s: по %d частотам макс. расхождение: S цепи (волновой расчёт против net_s) %.1e; e %.1e; |свой| %.1e; |утечка| %.1e; sig %.1e; КЭ %.1e; потери %.1e" % (
    tag, m["params"]["theta"], m["params"]["phi"], " ".join("%.1f/%.1f" % q for q in net), len(idx), w["n"], w["e"], w["own"], w["leak"], w["sig"], w["ke"], w["loss"]))
