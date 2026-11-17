# -*- coding: utf-8 -*-
"""Обработка ячейки: K_стU линейных портов, идеальный мост 90° (Г_R, Г_L, развязка), эллиптичность и потери.
  post.py tag [tag2 ...] [png=путь]
Мост взаимный: a_R = (1, -j)/√2, Г_R = a_Rᵀ S a_R. Поле из мод Флоке: Eθ ∝ S_TM, Eφ ∝ S_TE (TE - мода 1, TM - мода 2,
порядок сверить по Port Information). E_R = (Eθ + jEφ)/√2, E_L = (Eθ - jEφ)/√2."""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\starlink_mini\cst")


def load(tag):
    d = ROOT / "runs" / tag
    z = np.load(d / "data.npz")
    m = json.load(open(d / "metrics.json", encoding="utf-8"))
    return z, m


def g(z, a, b):
    for k in ("S%d%d_%d%d" % (a, 1, b, 1), "S%d_%d" % (a, b)):
        if k in z:
            return z[k]
    raise KeyError((a, b, list(z.keys())))


def fl(z, mode, port):
    for k in ("SZmax%d_%d1" % (mode, port), "SZmax%d_%d" % (mode, port)):
        if k in z:
            return z[k]
    raise KeyError((mode, port, list(z.keys())))


def vs(x):
    x = np.abs(x)
    return (1 + x) / (1 - np.minimum(x, 0.999))


def analyze(tag):
    z, m = load(tag)
    f = z["f"]
    s11, s22, s12, s21 = g(z, 1, 1), g(z, 2, 2), g(z, 1, 2), g(z, 2, 1)
    # Идеальный взаимный мост. Вход RHCP: a_R = (1, +j)/√2 (порт A = 1, порт B = 2; согласовано с решёткой arr.py,
    # проверено по ДН фрагмента), вход LHCP: a_L = (1, -j)/√2. Отражённая волна b = S·a (точно, без условия S12 = S21):
    #   на свой вход моста  Г_свой = aᵀ·b,  в соседний вход  утечка = a_другойᵀ·b,  полное e = |b| = √(|Г_свой|² + |утечка|²).
    # (17.11 до исправления метки R/L были обратными, а утечка считалась как (S11+S22)/2 - это верно только при S12 = S21.)
    b1R, b2R = (s11 + 1j * s12) / np.sqrt(2), (s21 + 1j * s22) / np.sqrt(2)
    b1L, b2L = (s11 - 1j * s12) / np.sqrt(2), (s21 - 1j * s22) / np.sqrt(2)
    gR, isoR = (b1R + 1j * b2R) / np.sqrt(2), (b1R - 1j * b2R) / np.sqrt(2)
    gL, isoL = (b1L - 1j * b2L) / np.sqrt(2), (b1L + 1j * b2L) / np.sqrt(2)
    eR = np.sqrt(np.abs(b1R) ** 2 + np.abs(b2R) ** 2)
    eL = np.sqrt(np.abs(b1L) ** 2 + np.abs(b2L) ** 2)
    out = dict(f=f, s11=s11, s22=s22, s12=s12, s21=s21, gR=gR, gL=gL, isoR=isoR, isoL=isoL, iso=isoR, eR=eR, eL=eL,
               kA_R=np.abs(b1R) * np.sqrt(2), kB_R=np.abs(b2R) * np.sqrt(2), kA_L=np.abs(b1L) * np.sqrt(2), kB_L=np.abs(b2L) * np.sqrt(2))
    try:
        te1, tm1, te2, tm2 = fl(z, 1, 1), fl(z, 2, 1), fl(z, 1, 2), fl(z, 2, 2)
        for nm, a2 in (("R", 1j), ("L", -1j)):
            Et = (tm1 + a2 * tm2) / np.sqrt(2)
            Ep = (te1 + a2 * te2) / np.sqrt(2)
            ER = (Et + 1j * Ep) / np.sqrt(2)
            EL = (Et - 1j * Ep) / np.sqrt(2)
            ar = (np.abs(ER) + np.abs(EL)) / np.maximum(np.abs(np.abs(ER) - np.abs(EL)), 1e-12)
            out["AR_" + nm] = 20 * np.log10(ar)
            out["co_" + nm] = ER if nm == "R" else EL
            out["x_" + nm] = EL if nm == "R" else ER
            out["xpol_" + nm] = 20 * np.log10(np.abs(out["x_" + nm]) / np.maximum(np.abs(out["co_" + nm]), 1e-12))
            pin = 1.0
            refl = (eR if nm == "R" else eL) ** 2
            out["loss_" + nm] = pin - refl - np.abs(Et) ** 2 - np.abs(Ep) ** 2
        for i in (1, 2):
            others = sum(np.abs(fl(z, k, i)) ** 2 for k in (1, 2))
            out["loss_%d" % i] = 1 - np.abs(g(z, i, i)) ** 2 - np.abs(g(z, 3 - i, i)) ** 2 - others
    except KeyError as e:
        out["err"] = str(e)
    return out, m


def summary(tag):
    o, m = analyze(tag)
    f = o["f"]
    rx = (f >= 10.7) & (f <= 12.7)
    tx = (f >= 14.0) & (f <= 14.5)
    eR, eL = o["eR"], o["eL"]
    s = "%-10s полное: R(Rx) %.2f L(Tx) %.2f | " % (tag, vs(eR)[rx].max(), vs(eL)[tx].max())
    s += "A %.2f B %.2f | R(Rx) %.2f L(Tx) %.2f | R весь %.2f L весь %.2f | развязка Rx %.1f Tx %.1f дБ | S12 ≤ %.1f" % (
        vs(o["s11"])[rx | tx].max(), vs(o["s22"])[rx | tx].max(), vs(o["gR"])[rx].max(), vs(o["gL"])[tx].max(),
        vs(o["gR"])[(f >= 10.7) & (f <= 14.5)].max(), vs(o["gL"])[(f >= 10.7) & (f <= 14.5)].max(),
        20 * np.log10(np.abs(o["iso"][rx]).max()), 20 * np.log10(np.abs(o["iso"][tx]).max()),
        20 * np.log10(np.abs(o["s12"][(f >= 10.7) & (f <= 14.5)]).max()))
    if "AR_R" in o:
        s += " | AR R(Rx) ≤ %.1f, L(Tx) ≤ %.1f дБ" % (o["AR_R"][rx].max(), o["AR_L"][tx].max())
        s += " | потери ≤ %.1f %%" % (100 * max(o["loss_1"][rx | tx].max(), o["loss_2"][rx | tx].max()))
    return s


if __name__ == "__main__":
    for t in sys.argv[1:]:
        if not t.startswith("png="):
            print(summary(t))
