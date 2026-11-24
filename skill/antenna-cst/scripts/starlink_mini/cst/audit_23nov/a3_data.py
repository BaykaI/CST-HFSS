# -*- coding: utf-8 -*-
"""Проверка данных data.npz: ключи, баланс мощности, взаимность, симметрия, полное отражение с цепью и без."""
import json
import sys
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
ROOT = Path(r"C:\WORK\starlink_mini\cst\runs")
np.set_printoptions(linewidth=200, precision=4, suppress=True)


def load(tag):
    z = np.load(ROOT / tag / "data.npz")
    return {k: z[k] for k in z.files}


def S4(z):
    n = 4
    return np.array([[z["S%d1_%d1" % (i + 1, j + 1)] for j in range(n)] for i in range(n)]).transpose(2, 0, 1)  # [f, out, in]


def T2(z):
    # [f, mode(0=TE,1=TM), in]
    return np.array([[z["SZmax%d_%d1" % (m, j + 1)] for j in range(4)] for m in (1, 2)]).transpose(2, 0, 1)


if __name__ == "__main__":
    for tag in sys.argv[1:]:
        z = load(tag)
        f = z["f"]
        print("=====", tag, " точек:", len(f), " f: %.3f..%.3f шаг %.4f" % (f[0], f[-1], f[1] - f[0]))
        print("ключи:", sorted(z.keys()))
        m = json.load(open(ROOT / tag / "metrics.json", encoding="utf-8"))
        print("metrics: mesh=%s solver=%s t_min=%.1f theta=%s phi=%s nfl=%s" % (
            m.get("mesh"), m.get("solver"), m.get("t_min"), m["params"]["theta"], m["params"]["phi"], m["params"]["nfl"]))
        S = S4(z)
        T = T2(z)
        # баланс мощности по каждому порту
        refl = (np.abs(S) ** 2).sum(axis=1)       # [f, in]
        rad = (np.abs(T) ** 2).sum(axis=1)        # [f, in]
        loss = 1 - refl - rad
        for fq in (10.0, 10.7, 11.7, 12.7, 13.4, 14.0, 14.25, 14.5, 15.0, 15.3, 15.45, 15.5):
            i = int(np.argmin(np.abs(f - fq)))
            print("  f=%6.3f: потери по портам 1..4: %s | отраж. %s | излуч. %s" % (
                f[i], " ".join("%6.3f" % q for q in loss[i]), " ".join("%5.3f" % q for q in refl[i]), " ".join("%5.3f" % q for q in rad[i])))
        print("  потери: мин %.4f на %.3f ГГц, макс %.4f на %.3f ГГц" % (
            loss.min(), f[np.unravel_index(loss.argmin(), loss.shape)[0]], loss.max(), f[np.unravel_index(loss.argmax(), loss.shape)[0]]))
        # взаимность
        rec = np.abs(S - S.transpose(0, 2, 1)).max()
        print("  взаимность max|S - S^T| = %.4f" % rec)
        i = int(np.argmin(np.abs(f - 14.25)))
        print("  |S| на 14,25 ГГц:\n", np.abs(S[i]))
        print("  фаза S на 14,25 ГГц, град:\n", np.degrees(np.angle(S[i])))
        i = int(np.argmin(np.abs(f - 11.7)))
        print("  |S| на 11,7 ГГц:\n", np.abs(S[i]))
        print("  |T| (TE; TM) на 11,7 ГГц:\n", np.abs(T[i]))
