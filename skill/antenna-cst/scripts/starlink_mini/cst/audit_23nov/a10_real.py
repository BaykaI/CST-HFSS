# -*- coding: utf-8 -*-
"""Проверка 5: что скрывают идеальные делители 180°, мост 90° и цепь согласования (численный опыт на готовых S-матрицах)."""
import math
import sys
import time

import numpy as np

sys.dont_write_bytecode = True
import lib

t0 = time.time()
net = lib.best_net()
F0 = 12.6
R2 = math.sqrt(2)


def bands(f):
    return (f >= 10.7) & (f <= 12.7), (f >= 14.0) & (f <= 14.5)


def cp_metrics(f, S, T, vA=None, vB=None):
    """Возвращает для входа R (приём) и L (передача): K полное, AR, излучённую долю."""
    rx, tx = bands(f)
    res = {s: lib.cp(S, T, s, vA, vB) for s in (1, -1)}
    band = (f >= 10.7) & (f <= 14.5)
    sR = 1 if np.mean(np.abs(res[1]["ER"][band]) ** 2 - np.abs(res[1]["EL"][band]) ** 2) >= 0 else -1
    R, L = res[sR], res[-sR]
    arR = lib.ar_db(R["ER"], R["EL"]); arL = lib.ar_db(L["EL"], L["ER"])
    return dict(kR=lib.vs(R["e"])[rx].max(), kL=lib.vs(L["e"])[tx].max(), arR=arR[rx].max(), arL=arL[tx].max(),
                radR=R["rad"][rx].min(), radL=L["rad"][tx].min(), eR=R["e"], eL=L["e"])


def hybrid_bl(f, f0, z0=50.0, sections=1):
    """Шлейфный мост 3 дБ из идеальных ТЕМ-линий. sections=1: Zs = Z0/√2, Zp = Z0. sections=2: трёхшлейфный (Zp крайние Z0/(√2-1)... упрощённо по Риду-Уилеру).
    Порты: 1 вход, 2 прямой, 3 связанный, 4 развязанный. Возвращает S[f, 4, 4]."""
    th = (math.pi / 2) * f / f0
    c, s = np.cos(th), np.sin(th)
    t2 = np.tan(th / 2)
    out = []
    if sections == 1:
        zs = [z0 / R2]; yp = [1 / z0, 1 / z0]
    else:
        # двухсекционный (три шлейфа) мост 3 дБ: крайние шлейфы Z0*(√2+1) = 120,7 Ом, средний Z0*√2... (вариант Мюррея-Лэмба): Zs = Z0/√2 ... используем
        # классические значения: Y1 = Y3 = (√2 - 1)/Z0, Y2 = √2/Z0, последовательные линии Z0/√2*... = Z0 (при этих шлейфах Zs = Z0/ (2^0.25)^2?)
        zs = [z0 / R2 * math.sqrt(R2), z0 / R2 * math.sqrt(R2)]      # 59,46 Ом
        yp = [(R2 - 1) / z0, R2 / z0 / math.sqrt(R2) * math.sqrt(R2) / R2 * R2 / R2 * 1.0, (R2 - 1) / z0]
        yp[1] = R2 / z0 * (1 / math.sqrt(R2)) ** 2 * R2 / R2      # = 1/z0 ... уточняется ниже подбором
    Ge = []; Te = []
    for mode in ("e", "o"):
        A = np.ones_like(f, dtype=complex); B = np.zeros_like(f, dtype=complex)
        Cc = np.zeros_like(f, dtype=complex); D = np.ones_like(f, dtype=complex)

        def mul(A, B, Cc, D, a, b, c_, d):
            return A * a + B * c_, A * b + B * d, Cc * a + D * c_, Cc * b + D * d
        for k in range(len(yp)):
            y = (1j * t2 * yp[k]) if mode == "e" else (-1j / t2 * yp[k])
            A, B, Cc, D = mul(A, B, Cc, D, 1, 0, y, 1)
            if k < len(zs):
                A, B, Cc, D = mul(A, B, Cc, D, c, 1j * zs[k] * s, 1j * s / zs[k], c)
        den = A + B / z0 + Cc * z0 + D
        Ge.append((A + B / z0 - Cc * z0 - D) / den); Te.append(2 / den)
    s11 = (Ge[0] + Ge[1]) / 2; s41 = (Ge[0] - Ge[1]) / 2
    s21 = (Te[0] + Te[1]) / 2; s31 = (Te[0] - Te[1]) / 2
    S = np.zeros((len(f), 4, 4), complex)
    for i, row in enumerate(([s11, s21, s31, s41], [s21, s11, s41, s31], [s31, s41, s11, s21], [s41, s31, s21, s11])):
        for j, v in enumerate(row):
            S[:, i, j] = v
    return S


def with_hybrid(f, Se, Te, H):
    """Мост H: порты 2, 3 нагружены на эффективные порты элемента dA, dB (Se[f,2,2], Te[f,2 моды,2]).
    Возвращает S внешних портов (1, 4) [f,2,2] и поля [f, мода, внешний порт]."""
    e = [0, 3]; i = [1, 2]
    Hee = H[:, e][:, :, e]; Hei = H[:, e][:, :, i]; Hie = H[:, i][:, :, e]; Hii = H[:, i][:, :, i]
    I = np.eye(2)[None]
    M = np.linalg.inv(I - Hii @ Se)
    bi = M @ Hie                      # волны в элемент на единицу волны на внешнем порту
    Sx = Hee + Hei @ Se @ bi
    Tx = Te @ bi
    return Sx, Tx


def report_hybrid(tag, f, Se, Te, H, name):
    rx, tx = bands(f)
    Sx, Tx = with_hybrid(f, Se, Te, H)
    out = []
    for p in (0, 1):
        Ep, Et = Tx[:, 0, p], Tx[:, 1, p]
        ER, EL = (Et + 1j * Ep) / R2, (Et - 1j * Ep) / R2
        out.append(dict(own=Sx[:, p, p], leak=Sx[:, 1 - p, p], ER=ER, EL=EL, rad=np.abs(Et) ** 2 + np.abs(Ep) ** 2))
    band = (f >= 10.7) & (f <= 14.5)
    pR = 0 if np.mean(np.abs(out[0]["ER"][band]) ** 2 - np.abs(out[0]["EL"][band]) ** 2) >= 0 else 1
    R, L = out[pR], out[1 - pR]
    arR = lib.ar_db(R["ER"], R["EL"]); arL = lib.ar_db(L["EL"], L["ER"])
    eR = np.sqrt(np.abs(R["own"]) ** 2 + np.abs(R["leak"]) ** 2); eL = np.sqrt(np.abs(L["own"]) ** 2 + np.abs(L["leak"]) ** 2)
    print("    %-34s приём: K входа %.2f, полное K %.2f, развязка входов %.1f дБ, AR до %.2f дБ, излуч. от %.3f | "
          "передача: K входа %.2f, полное K %.2f, развязка %.1f дБ, AR до %.2f дБ, излуч. от %.3f" % (
              name, lib.vs(R["own"])[rx].max(), lib.vs(eR)[rx].max(), 20 * np.log10(np.abs(R["leak"])[rx].max()), arR[rx].max(), R["rad"][rx].min(),
              lib.vs(L["own"])[tx].max(), lib.vs(eL)[tx].max(), 20 * np.log10(np.abs(L["leak"])[tx].max()), arL[tx].max(), L["rad"][tx].min()))


# ---------------------------------------------------------------- параметры моста на краях полос
print("Шлейфный мост 3 дБ (один каскад, идеальные линии), сам по себе, нагружен на 50 Ом:")
for f0 in (12.6, 12.0, 13.0):
    ff = np.array([10.7, 11.7, 12.7, 14.0, 14.25, 14.5])
    H = hybrid_bl(ff, f0)
    print("  f0 = %.1f ГГц:" % f0)
    for i, fq in enumerate(ff):
        s11, s21, s31, s41 = H[i, 0, 0], H[i, 1, 0], H[i, 2, 0], H[i, 3, 0]
        print("     f = %5.2f: |S11| %.3f (%.1f дБ), |S41| %.3f (%.1f дБ), |S21| %.3f, |S31| %.3f, разбаланс %.2f дБ, разность фаз %.1f°" % (
            fq, abs(s11), 20 * math.log10(abs(s11) + 1e-9), abs(s41), 20 * math.log10(abs(s41) + 1e-9), abs(s21), abs(s31),
            20 * math.log10(abs(s21) / abs(s31)), math.degrees(np.angle(s21 / s31))))

for tag in ("o8_056", "s4_t55_p090", "s4_t55_p000"):
    f, S, T = lib.load(tag)
    rx, tx = bands(f)
    Sn, Tn = lib.embed(S, T, net, f)
    print("=====", tag)
    m = cp_metrics(f, Sn, Tn)
    print("  идеальные делители и мост, цепь без потерь: K приём %.3f, передача %.3f; AR %.2f / %.2f дБ; излуч. от %.3f / %.3f" % (
        m["kR"], m["kL"], m["arR"], m["arL"], m["radR"], m["radL"]))
    # ---- A. делители 180° с развязкой, но с ошибкой фазы/амплитуды (одинаковой в обеих парах)
    print("  A. Делители 180° с развязкой, ошибка одинакова в обеих парах:")
    for name, dph, damp in (("фаза +5°", 5, 0), ("фаза +10°", 10, 0), ("фаза +20°", 20, 0), ("амплитуда 0,5 дБ", 0, 0.5), ("амплитуда 1 дБ", 0, 1.0),
                            ("фаза 10° и 0,5 дБ", 10, 0.5)):
        r = 10 ** (damp / 20)
        v = np.array([1.0, -r * np.exp(1j * math.radians(dph))]); v = v / np.linalg.norm(v)
        vA = np.array([v[0], v[1], 0, 0]); vB = np.array([0, 0, v[0], v[1]])
        m = cp_metrics(f, Sn, Tn, vA, vB)
        print("     %-20s K приём %.2f, передача %.2f; AR %.2f / %.2f дБ; излуч. от %.3f / %.3f" % (name, m["kR"], m["kL"], m["arR"], m["arL"], m["radR"], m["radL"]))
    # линия задержки λ/2 на f0 в одном плече (фаза -π f/f0)
    for f0 in (12.6, 12.0, 13.0):
        ph = np.exp(-1j * math.pi * f / f0)
        vA = np.zeros((len(f), 4), complex); vB = np.zeros((len(f), 4), complex)
        vA[:, 0] = 1 / R2; vA[:, 1] = ph / R2; vB[:, 2] = 1 / R2; vB[:, 3] = ph / R2
        m = cp_metrics(f, Sn, Tn, vA, vB)
        err = lambda fq: 180 * (fq / f0 - 1)
        print("     полуволновая линия на %.1f ГГц (ошибка фазы %.0f°..%.0f° в приёме, %.0f°..%.0f° в передаче): K приём %.2f, передача %.2f; AR %.2f / %.2f дБ; излуч. от %.3f / %.3f" % (
            f0, err(10.7), err(12.7), err(14.0), err(14.5), m["kR"], m["kL"], m["arR"], m["arL"], m["radR"], m["radL"]))
    # ---- B. реальный шлейфный мост
    print("  B. Шлейфный мост (идеальные делители 180°, цепь без потерь):")
    V = np.array([lib.VA, lib.VB])
    Se = np.einsum("ai,fij,bj->fab", V, Sn, V)
    Te = np.einsum("fmj,bj->fmb", Tn, V)
    Hi = np.zeros((len(f), 4, 4), complex)
    for (i, j), v in {(0, 1): -1j / R2, (0, 2): -1 / R2, (3, 1): -1 / R2, (3, 2): -1j / R2}.items():
        Hi[:, i, j] = v; Hi[:, j, i] = v
    report_hybrid(tag, f, Se, Te, Hi, "идеальный мост")
    for f0 in (12.0, 12.6, 13.0):
        report_hybrid(tag, f, Se, Te, hybrid_bl(f, f0), "шлейфный, f0 = %.1f ГГц" % f0)
    # ---- C. потери и допуски цепи
    print("  C. Цепь согласования:")
    for name, al in (("потери 0,05 дБ/мм (гладкая медь, оценка)", 0.05), ("потери 0,08 дБ/мм (с шероховатостью)", 0.08)):
        lam_g = 299.792458 / (F0 * math.sqrt(3.66))
        beta = 2 * math.pi / lam_g                       # рад/мм на F0
        a_np = al / 8.686                                # Нп/мм
        Sl, Tl = lib.embed(S, T, net, f, loss=a_np / beta)
        m = cp_metrics(f, Sl, Tl)
        m0 = cp_metrics(f, Sn, Tn)
        print("     %-42s K приём %.2f, передача %.2f; излуч. доля от %.3f / %.3f (без потерь %.3f / %.3f): доп. потери %.2f / %.2f дБ" % (
            name, m["kR"], m["kL"], m["radR"], m["radL"], m0["radR"], m0["radL"],
            10 * math.log10(m0["radR"] / m["radR"]), 10 * math.log10(m0["radL"] / m["radL"])))
    if tag == "o8_056":
        rng = np.random.default_rng(7)
        for name, dz, dl in (("Z ±5 %, длина ±1 %", 0.05, 0.01), ("Z ±10 %, длина ±2 %", 0.10, 0.02)):
            ks = []
            for _ in range(300):
                nn = [(z * (1 + dz * rng.uniform(-1, 1)), th * (1 + dl * rng.uniform(-1, 1))) for z, th in net]
                Sx, Tx = lib.embed(S, T, nn, f)
                m = cp_metrics(f, Sx, Tx)
                ks.append((m["kR"], m["kL"]))
            ks = np.array(ks)
            print("     допуск %-22s (равномерно, 300 проб, одинаково на всех 4 линиях): K приём медиана %.2f, 90 %% %.2f, макс %.2f; передача медиана %.2f, 90 %% %.2f, макс %.2f" % (
                name, np.median(ks[:, 0]), np.percentile(ks[:, 0], 90), ks[:, 0].max(), np.median(ks[:, 1]), np.percentile(ks[:, 1], 90), ks[:, 1].max()))
        # сдвиг eps платы: все электрические длины * (1 + d)
        for d in (-0.02, -0.01, 0.01, 0.02):
            nn = [(z, th * (1 + d)) for z, th in net]
            Sx, Tx = lib.embed(S, T, nn, f)
            m = cp_metrics(f, Sx, Tx)
            print("     электрическая длина цепи %+.0f %%: K приём %.2f, передача %.2f" % (100 * d, m["kR"], m["kL"]))
print("время %.1f с" % (time.time() - t0))
