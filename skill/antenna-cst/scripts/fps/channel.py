# -*- coding: utf-8 -*-
"""Каскад канала элемента (многомодовые порты):
  10x5 eps2.55 -> [переход trF] -> стержень: [аттенюатор m_a] [ядро Фарадея m] -> [trF обратный] -> [ридж rF] -> Вивальди
Все блоки - CST S по модам (стержень: 2 моды x/y на каждом торце). Внутренние соединения - звёздное
произведение по совпадающим модам. Результат - 2-портовая S канала от (m, m_a) на сетке частот.

  channel.py            -> таблица по m (m_a = 0) и по m_a (m = +1), out/channel_*.json"""
import json
import re
import sys
from pathlib import Path

import numpy as np
from scipy.interpolate import PchipInterpolator

W = Path(r"C:\WORK\fps")
OUT = W / "out"
import os
CORE = os.environ.get("CORE_FMT", "core_M4pi1200_Lf56_Mp1200_Lp5.72_m%+.2f")
ATT = os.environ.get("ATT_FMT", "att_M4pi1200_La22_Lr14_Lt4_tf0.1_Rs100_m%g")
TRF = os.environ.get("TR_TAG", "trF_full")
M_CORE = [1.0, 0.875, 0.75, 0.625, 0.5, 0.375, 0.25, 0.125, 0.0, -0.125, -0.25, -0.375, -0.5, -0.625, -0.75, -0.875, -1.0]
M_ATT = [1, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.2, 0]


def load(tag, f=None):
    """-> (f, S[nf, n, n], список (порт, мода))."""
    d = json.load(open(OUT / (tag + ".json")))
    keys = [k for k in d if k.startswith("S")]
    pm = set()
    parsed = {}
    for k in keys:
        m = re.match(r"S(\d+)(?:\((\d+)\))?,(\d+)(?:\((\d+)\))?$", k)
        a = (int(m.group(1)), int(m.group(2) or 1))
        b = (int(m.group(3)), int(m.group(4) or 1))
        pm |= {a, b}
        parsed[k] = (a, b)
    pm = sorted(pm)
    idx = {p: i for i, p in enumerate(pm)}
    ff = np.array(d["f"])
    S = np.zeros((len(ff), len(pm), len(pm)), complex)
    for k, (a, b) in parsed.items():
        S[:, idx[a], idx[b]] = [complex(*z) for z in d[k]]
    if f is not None:
        S = np.array([[np.interp(f, ff, S[:, i, j].real) + 1j * np.interp(f, ff, S[:, i, j].imag)
                       for j in range(len(pm))] for i in range(len(pm))]).transpose(2, 0, 1)
        ff = f
    return ff, S, pm


def connect(SA, pa, SB, pb, pairs):
    """Соединить сеть A (порты pa) и B (порты pb) по парам (порт A, порт B).
    Возвращает S и список внешних портов (('A', p) ..., ('B', p) ...)."""
    nf = SA.shape[0]
    ia = [pa.index(a) for a, _ in pairs]
    ib = [pb.index(b) for _, b in pairs]
    ea = [i for i in range(len(pa)) if i not in ia]
    eb = [i for i in range(len(pb)) if i not in ib]
    n = len(pairs)
    out = np.zeros((nf, len(ea) + len(eb), len(ea) + len(eb)), complex)
    for k in range(nf):
        A, B = SA[k], SB[k]
        Aee, Aei, Aie, Aii = A[np.ix_(ea, ea)], A[np.ix_(ea, ia)], A[np.ix_(ia, ea)], A[np.ix_(ia, ia)]
        Bee, Bei, Bie, Bii = B[np.ix_(eb, eb)], B[np.ix_(eb, ib)], B[np.ix_(ib, eb)], B[np.ix_(ib, ib)]
        # волны на соединении: a_B = b_A (внутр.), a_A = b_B
        I = np.eye(n)
        M1 = np.linalg.inv(I - Bii @ Aii)
        M2 = np.linalg.inv(I - Aii @ Bii)
        out[k, :len(ea), :len(ea)] = Aee + Aei @ M1 @ Bii @ Aie
        out[k, :len(ea), len(ea):] = Aei @ M1 @ Bie
        out[k, len(ea):, :len(ea)] = Bei @ M2 @ Aie
        out[k, len(ea):, len(ea):] = Bee + Bei @ M2 @ Aii @ Bie
    ports = [("A", pa[i]) for i in ea] + [("B", pb[i]) for i in eb]
    return out, ports


def flip(S, pm):
    """Развернуть 2-портовую (многомодовую) сеть: порт 1 <-> порт 2."""
    return S, [(3 - p, md) for p, md in pm]


class Interp:
    """PCHIP по уровню m для амплитуды и развёрнутой фазы каждого элемента S."""
    def __init__(self, levels, tag_fmt, f):
        self.lv = np.array(sorted(levels))
        mats = []
        for m in self.lv:
            _, S, pm = load(tag_fmt % m, f)
            mats.append(S)
        self.pm = pm
        A = np.array(mats)                          # [m, f, i, j]
        self.amp = PchipInterpolator(self.lv, np.abs(A), axis=0)
        self.pha = PchipInterpolator(self.lv, np.unwrap(np.angle(A), axis=0), axis=0)

    def __call__(self, m):
        return self.amp(m) * np.exp(1j * self.pha(m))


class Channel:
    def __init__(self, f=None):
        f0, _, _ = load(TRF)
        self.f = f if f is not None else f0[(f0 >= 13.0) & (f0 <= 15.5)]
        _, self.T, self.pT = load(TRF, self.f)          # 1: 10x5 (1 мода), 2: стержень (2 моды)
        _, self.R, self.pR = load("rF_full", self.f)          # 1: 10x5, 2: ридж Вивальди
        self.core = Interp(M_CORE, CORE, self.f)
        self.att = Interp(M_ATT, ATT, self.f)

    def S(self, m, ma):
        C = self.core(m)
        A = self.att(ma)
        pc, pa = self.core.pm, self.att.pm
        # trF -> att
        S1, p1 = connect(self.T, self.pT, A, pa, [((2, 1), (1, 1)), ((2, 2), (1, 2))])
        # -> core
        p1 = [pp for _, pp in p1]                       # ('A',(1,1)) -> (1,1); ('B',(2,k)) -> (2,k)
        S2, p2 = connect(S1, p1, C, pc, [((2, 1), (1, 1)), ((2, 2), (1, 2))])
        p2 = [pp for _, pp in p2]
        # -> trF обратный (стержень -> 10x5)
        Tr, pTr = flip(self.T, self.pT)
        S3, p3 = connect(S2, p2, Tr, pTr, [((2, 1), (1, 1)), ((2, 2), (1, 2))])
        p3 = [pp for _, pp in p3]
        # -> ридж
        S4, p4 = connect(S3, p3, self.R, self.pR, [((2, 1), (1, 1))])
        return S4                                         # 2x2: порт 1 = 10x5 вход, порт 2 = Вивальди


if __name__ == "__main__":
    ch = Channel()
    f = ch.f
    idx = [np.argmin(abs(f - q)) for q in (13.5, 14.25, 15.0)]
    band = (f >= 13.5) & (f <= 15.0)
    ref = ch.S(1.0, 0.0)[:, 1, 0]
    print("   m    | фаза отн. m=+1 13.5/14.25/15 | IL 14.25, дБ | |S11| макс | |S22| макс | невзаимн., °")
    res = {}
    for m in np.linspace(1, -1, 17):
        S = ch.S(m, 0.0)
        ph = -np.degrees(np.unwrap(np.angle(S[:, 1, 0] / ref)))
        print(" %+.3f | %7.1f %7.1f %7.1f | %5.2f | %6.1f | %6.1f | %4.1f" % (
            m, *[ph[i] for i in idx], -20 * np.log10(abs(S[idx[1], 1, 0])),
            20 * np.log10(abs(S[band, 0, 0])).max(), 20 * np.log10(abs(S[band, 1, 1])).max(),
            abs(np.degrees(np.angle(S[band, 0, 1] / S[band, 1, 0]))).max()))
    print("\n  m_a  | ослабление 13.5/14.25/15, дБ | фаза 14.25 отн. m_a=0 | |S11| макс")
    r0 = ch.S(1.0, 0.0)[:, 1, 0]
    for ma in [0, 0.2, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9]:
        S = ch.S(1.0, ma)
        att = -20 * np.log10(abs(S[:, 1, 0]) / abs(r0))
        print(" %.2f | %6.2f %6.2f %6.2f | %6.1f | %6.1f" % (
            ma, *[att[i] for i in idx], np.degrees(np.angle(S[idx[1], 1, 0] / r0[idx[1]])),
            20 * np.log10(abs(S[band, 0, 0])).max()))
