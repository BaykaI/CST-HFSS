# -*- coding: utf-8 -*-
"""Подгонка идеальной пары связанных линий под S-параметры из CST: эквивалентные Ze, Zo, задержки мод.

Модель: отрезок связанных линий (Ze, Zo, задержки te, to, затухания ae, ao) между линиями 50 Ом с задержкой tf.
  S11 = (Ге + Го)/2, S31 = (Ге - Го)/2, S21 = (Те + То)/2, S41 = (Те - То)/2.
Нужна, чтобы понять, куда двигать ширину и зазор (Z0 = sqrt(Ze*Zo), связь C = (Ze - Zo)/(Ze + Zo)).

  python cfit.py <имя варианта> [...]
"""
import sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

import langemetrics as lm

Z0 = 50.0


def mode(f, Z, t, a):
    th = 2 * np.pi * f * t - 1j * a * f / 12.6          # комплексная электрическая длина
    z = Z / Z0
    den = 2 * np.cos(th) + 1j * (z + 1 / z) * np.sin(th)
    return 1j * (z - 1 / z) * np.sin(th) / den, 2 / den


def model(p, f):
    Ze, Zo, te, to, tf, ae, ao, af = p
    Ge, Te = mode(f, Ze, te, ae)
    Go, To = mode(f, Zo, to, ao)
    ph = np.exp(-2j * (2 * np.pi * f * tf - 1j * af * f / 12.6))
    return np.stack([(Ge + Go) / 2 * ph, (Te + To) / 2 * ph, (Ge - Go) / 2 * ph, (Te - To) / 2 * ph])


def fit(f, S):
    y = np.stack([S[:, 0, 0], S[:, 1, 0], S[:, 2, 0], S[:, 3, 0]])
    best = None
    for te0 in (0.02, 0.03, 0.04):
        for tf0 in (0.01, 0.02, 0.03):
            p0 = [120, 20, te0, te0 * 0.85, tf0, 0.02, 0.02, 0.01]

            def res(p):
                d = model(p, f) - y
                return np.concatenate([d.real.ravel(), d.imag.ravel()])
            r = least_squares(res, p0, bounds=([40, 5, 0.005, 0.005, 0, 0, 0, 0], [300, 60, 0.08, 0.08, 0.06, 0.5, 0.5, 0.2]))
            if best is None or r.cost < best.cost:
                best = r
    p = best.x
    rms = float(np.sqrt(2 * best.cost / y.size))
    Ze, Zo = p[0], p[1]
    return dict(Ze=float(Ze), Zo=float(Zo), Z0c=float(np.sqrt(Ze * Zo)), C_dB=float(-20 * np.log10((Ze - Zo) / (Ze + Zo))),
                te_ps=float(p[2] * 1000), to_ps=float(p[3] * 1000), tf_ps=float(p[4] * 1000),
                f0e=float(0.25 / p[2]), f0o=float(0.25 / p[3]), ae=float(p[5]), ao=float(p[6]), af=float(p[7]), rms=rms)


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        f, S = lm.read_snp(Path(r"C:\WORK\lange\results") / (tag + ".s4p"))
        r = fit(f, S)
        print("%-14s Ze %.1f Zo %.2f | Z0 %.1f Ом, связь %.2f дБ | четверть волны: чётн. %.1f ГГц, нечётн. %.1f ГГц | подвод %.1f пс | "
              "невязка %.3f" % (tag, r["Ze"], r["Zo"], r["Z0c"], r["C_dB"], r["f0e"], r["f0o"], r["tf_ps"], r["rms"]))
