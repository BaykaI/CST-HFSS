# -*- coding: utf-8 -*-
"""Синтез возбуждения по покомпонентному расчёту (gen_ports.py): ДН элементов в составе решётки + матрица S.
Порты одной четверти посчитаны явно, остальные восстанавливаются зеркальным отражением:
  x → −x: порт +y переходит в порт +y, поле E'(θ, φ) = (−Ex, Ey, Ez) в направлении (θ, 180° − φ);
  y → −y: мода TE11 с E ∥ y меняет знак, поле E'(θ, φ) = (−Ex, Ey, −Ez) в направлении (θ, −φ);
  S_{i, M(q)} = S_{M(i), q} (знаки при y-отражении сокращаются).
Метрики - как в metrics.py: КНД ко-пол. (Людвиг-3, y), УБЛ по полусфере (бассейн главного лепестка), активный КСВН."""
import json
import os
import re
from collections import deque

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "work")
TH = np.arange(0, 181, 1.0)
PH = np.arange(0, 360, 3.0)
THr, PHr = np.meshgrid(np.radians(TH), np.radians(PH), indexing="ij")
FR = ("33", "34", "35")
SIN = np.sin(THr)
DA = np.radians(1.0) * np.radians(3.0)


def sph2cart(Et, Ep):
    ct, st, cp, sp_ = np.cos(THr), np.sin(THr), np.cos(PHr), np.sin(PHr)
    return Et * ct * cp - Ep * sp_, Et * ct * sp_ + Ep * cp, -Et * st


def cart2sph(Ex, Ey, Ez):
    ct, st, cp, sp_ = np.cos(THr), np.sin(THr), np.cos(PHr), np.sin(PHr)
    return Ex * ct * cp + Ey * ct * sp_ - Ez * st, -Ex * sp_ + Ey * cp


IPX = np.array([int(round(((180 - p) % 360) / 3)) % len(PH) for p in PH])     # φ → 180° − φ
IPY = np.array([int(round(((-p) % 360) / 3)) % len(PH) for p in PH])          # φ → −φ


def mirror(Et, Ep, mx, my):
    Ex, Ey, Ez = sph2cart(Et, Ep)
    if mx:
        Ex, Ey, Ez = -Ex[:, IPX], Ey[:, IPX], Ez[:, IPX]
    if my:
        Ex, Ey, Ez = -Ex[:, IPY], Ey[:, IPY], -Ez[:, IPY]
    return cart2sph(Ex, Ey, Ez)


class Array:
    def __init__(self, name):
        S = json.load(open(os.path.join(W, name + "_out", "summary.json"), encoding="utf-8"))
        self.name = name
        self.pos = np.array([p[:2] for p in S["ports"]])                        # порты 1..N
        N = len(self.pos)
        self.N = N
        exc = S["spec"]["exc_ports"]
        key = {(round(x, 3), round(y, 3)): i for i, (x, y) in enumerate(self.pos)}
        self.map = []                                                              # для порта n: (q, mx, my)
        for x, y in self.pos:
            q = key[(round(abs(x), 3), round(abs(y), 3))]
            assert q + 1 in exc, (x, y)
            self.map.append((q, x < -1e-6, y < -1e-6))
        # ДН возбуждений четверти
        ffq = {}
        for k, v in S["ff"].items():
            f, lab = k.split("|")
            m = re.search(r"(\d+)", lab)
            ffq[(f, int(m.group(1)) - 1)] = v["file"]
        self.E = {}
        for f in FR:
            Et = np.zeros((N, len(TH), len(PH)), complex)
            Ep = np.zeros_like(Et)
            for n, (q, mx, my) in enumerate(self.map):
                a = np.loadtxt(ffq[(f, q)])
                et = (a[:, 0] * np.exp(1j * np.radians(a[:, 1]))).reshape(len(TH), len(PH))
                ep = (a[:, 2] * np.exp(1j * np.radians(a[:, 3]))).reshape(len(TH), len(PH))
                Et[n], Ep[n] = mirror(et, ep, mx, my)
            self.E[f] = (Et, Ep)
        # матрица S(f): столбцы четверти явно, остальные отражением
        cols = {}
        for it, d in S["s"].items():
            m = re.search(r"S-Parameters\\S(\d+),(\d+)", it)
            if m and isinstance(d, dict):
                cols[(int(m.group(1)) - 1, int(m.group(2)) - 1)] = np.array([complex(*z) for z in d["y"]])
                fx = np.array(d["x"])
        sel = (fx >= 33 - 1e-9) & (fx <= 35 + 1e-9)
        self.fs = fx[sel][::5]
        idx = np.where(sel)[0][::5]
        self.S = np.zeros((len(self.fs), N, N), complex)
        for j, (qj, mx, my) in enumerate(self.map):
            for i in range(N):
                ii = self.mirror_port(i, mx, my)
                self.S[:, i, j] = cols[(ii, qj)][idx]
        sp = S["spec"]
        if sp.get("stagger"):                                                      # приведение портов нечётных рядов к общей плоскости
            R0 = sp["elem"]["guide"][0][0]
            dd = np.array([sp["stagger"] if int(round(y / sp["rowpitch"])) % 2 else 0.0 for x, y in self.pos])
            def beta(f):
                k = 2 * np.pi * f / 299.792458
                return np.sqrt(k ** 2 - (1.8412 / R0) ** 2)
            for f in FR:
                ph = np.exp(-1j * beta(float(f)) * dd)[:, None, None]
                Et, Ep = self.E[f]
                self.E[f] = (Et * ph, Ep * ph)
            for k, f in enumerate(self.fs):
                p = np.exp(-1j * beta(f) * dd)
                self.S[k] *= np.outer(p, p)

    def mirror_port(self, i, mx, my):
        x, y = self.pos[i]
        x, y = (-x if mx else x), (-y if my else y)
        return int(np.argmin(np.hypot(self.pos[:, 0] - x, self.pos[:, 1] - y)))

    def field(self, a, f):
        Et, Ep = self.E[f]
        return np.tensordot(a, Et, 1), np.tensordot(a, Ep, 1)

    def metrics(self, a, f):
        Et, Ep = self.field(a, f)
        Eco = Et * np.sin(PHr) + Ep * np.cos(PHr)
        U = abs(Et) ** 2 + abs(Ep) ** 2
        D = 10 * np.log10(4 * np.pi * abs(Eco) ** 2 / ((U * SIN).sum() * DA) + 1e-30)
        return beam(D)

    def vswr(self, a):
        g = np.abs(np.einsum("fij,j->fi", self.S, a) / a)
        return float(((1 + g) / (1 - np.minimum(g, 0.999))).max())


def beam(D):
    """Как metrics.beam2d: максимум в верхней полусфере, бассейн главного лепестка заливкой по убыванию, УБЛ вне его."""
    up = TH <= 90
    Du = D[up]
    it, ip = np.unravel_index(np.argmax(Du), Du.shape)
    seen = np.zeros_like(Du, bool)
    seen[it, ip] = True
    q = deque([(it, ip)])
    nt, npp = Du.shape
    while q:
        i, j = q.popleft()
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            a_, b_ = i + di, (j + dj) % npp
            if a_ < 0:
                a_, b_ = 0, (j + npp // 2) % npp
            if a_ >= nt or seen[a_, b_]:
                continue
            if Du[a_, b_] <= Du[i, j] + 0.05:
                seen[a_, b_] = True
                q.append((a_, b_))
    if it == 0:
        seen[0, :] = True
    rest = np.where(seen, -99, Du)
    io = np.unravel_index(np.argmax(rest), Du.shape)
    return {"D": float(Du[it, ip]), "th": float(TH[it]), "ph": float(PH[ip]), "sll": float(rest.max() - Du[it, ip]),
            "sll_at": (float(TH[io[0]]), float(PH[io[1]]))}


SCANS = {"bs": (0.0, 0.0), "E20": (20.0, 90.0), "H20": (20.0, 0.0), "D20": (float(np.degrees(np.arcsin(np.sqrt(2) * np.sin(np.radians(20))))), 45.0)}


def steer(pos, amp, th0, ph0, f0=34.0):
    k = 2 * np.pi * f0 / 299.792458
    u0, v0 = np.sin(np.radians(th0)) * np.cos(np.radians(ph0)), np.sin(np.radians(th0)) * np.sin(np.radians(ph0))
    return amp * np.exp(-1j * k * (pos[:, 0] * u0 + pos[:, 1] * v0))


def evaluate(arr, amp, cases=("bs", "E20", "H20", "D20")):
    """amp - вещественные амплитуды портов (порядок arr.pos). -> {case: {f: beam}, 'vswr': макс. по всем лучам}"""
    out, vs = {}, []
    for c in cases:
        a = steer(arr.pos, np.asarray(amp, float), *SCANS[c])
        out[c] = {f: arr.metrics(a, f) for f in FR}
        vs.append(arr.vswr(a))
    out["vswr"] = max(vs)
    out["worst"] = max(out[c][f]["sll"] for c in cases for f in FR)
    out["Dbs"] = float(np.mean([out["bs"][f]["D"] for f in FR])) if "bs" in cases else None
    return out
