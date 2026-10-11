# -*- coding: utf-8 -*-
"""Пластина: разность фаз диагональных поляризаций на мм (по длинам 4 и 6 мм),
длина на 90°, связь диагоналей, потери. Mp = 2200 (остаточная) и 2900 (насыщение), Hq = 10 / 100 Э."""
import json
import math
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\fps")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
import sys
CASES = [tuple(map(int, c.split(","))) for c in sys.argv[1:]] or [(2200, 10), (2900, 10), (2900, 100)]
LENS = (6.0, 8.0) if len(sys.argv) > 1 else (4.0, 6.0)
import os
PEX = os.environ.get("PLATE_EXTRA", "").split()
tg = lambda M, H, L: "pl_M%d_H%d_L%g" % (M, H, L) + "".join("_" + a.replace("=", "") for a in PEX)



def run(a):
    M, H, L = a
    if not (W / "out" / (tg(M, H, L) + ".json")).exists():
        subprocess.run([PY, "-u", str(W / "faraday_plate.py"), tg(M, H, L), "Mp=%g" % M, "Hq=%g" % H, "Lp=%g" % L] + PEX,
                       capture_output=True, cwd=str(W), timeout=3600)


def diag(t):
    d = json.load(open(W / "out" / (t + ".json")))
    f = np.array(d["f"])
    T = np.zeros((len(f), 2, 2), complex)
    for i in (1, 2):
        for j in (1, 2):
            T[:, i - 1, j - 1] = [complex(*z) for z in d["S2(%d),1(%d)" % (i, j)]]
    d1 = np.array([1, 1]) / math.sqrt(2)
    d2 = np.array([1, -1]) / math.sqrt(2)
    return f, (T @ d1) @ d1, (T @ d2) @ d2, (T @ d1) @ d2


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(run, [(M, H, L) for M, H in CASES for L in LENS]))
    print("Mp, Гс | Hq, Э | Δφ диагоналей °/мм: 13.5 / 14.25 / 15 | длина на 90° (14.25), мм | связь диагоналей, дБ | |t| мин, дБ (6 мм)")
    for M, H in CASES:
        f, a1, a2, x_a = diag(tg(M, H, LENS[0]))
        _, b1, b2, x_b = diag(tg(M, H, LENS[1]))
        # разность фаз диагоналей на длине L; на мм - по разности длин (однозначно)
        dpa = np.angle(a1 / a2)
        dpb = np.angle(b1 / b2)
        per = np.degrees(np.angle(np.exp(1j * (dpb - dpa)))) / (LENS[1] - LENS[0])
        v = [per[np.argmin(abs(f - x))] for x in (13.5, 14.25, 15.0)]
        band = (f >= 13.5) & (f <= 15.0)
        xmax = 20 * np.log10(abs(x_b[band]) + 1e-12).max()
        tmin = 20 * np.log10(np.minimum(abs(b1[band]), abs(b2[band]))).min()
        print("%5d  | %4d  | %6.2f / %6.2f / %6.2f                 | %6.2f                  | %6.1f              | %.2f"
              % (M, H, v[0], v[1], v[2], 90 / abs(v[1]) if abs(v[1]) > 1e-3 else float("inf"), xmax, tmin))
