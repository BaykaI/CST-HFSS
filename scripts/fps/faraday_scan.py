# -*- coding: utf-8 -*-
"""Перебор участка Фарадея: сторона стержня s x 4piMr x (m = +1, -1); 4 параллельно.
Затем разбор: передача круговой волны, дифференциальная фаза на мм, потери, отсечка."""
import json
import math
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\fps")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
S_LIST = [2.8, 3.1, 3.4, 3.8]
M_LIST = [1200, 1600, 2200]
LF = 20.0


def tag(s, M, sg):
    return "fs_s%.1f_M%d_%s" % (s, M, "p" if sg > 0 else "n")


def run(args):
    s, M, sg = args
    t = tag(s, M, sg)
    if (W / "out" / (t + ".json")).exists():
        return
    subprocess.run([PY, "-u", str(W / "faraday_section.py"), t, "s=%g" % s, "M4pi=%g" % M, "Lf=%g" % LF,
                    "mlev=1", "msign=%g" % sg], capture_output=True, cwd=str(W), timeout=3600)


def circ(d):
    f = np.array(d["f"])
    T = np.zeros((len(f), 2, 2), complex)
    for i in (1, 2):
        for j in (1, 2):
            T[:, i - 1, j - 1] = [complex(*z) for z in d["S2(%d),1(%d)" % (i, j)]]
    out = {}
    for sgn, name in ((1, "+"), (-1, "-")):
        e = np.array([1, 1j * sgn]) / math.sqrt(2)
        y = T @ e
        co = y @ e.conj()
        cx = y @ np.array([1, -1j * sgn]).conj() / math.sqrt(2)
        out[name] = (co, cx)
    return f, out


if __name__ == "__main__":
    jobs = [(s, M, sg) for s in S_LIST for M in M_LIST for sg in (1, -1)]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(run, jobs))
    band = None
    print("s, мм | 4πMr, Гс | Δφ (круг. +), °/мм: 13.5 / 14.25 / 15 | |S21| мин в полосе, дБ | кросс-пол., дБ")
    for s in S_LIST:
        for M in M_LIST:
            try:
                dp = json.load(open(W / "out" / (tag(s, M, 1) + ".json")))
                dn = json.load(open(W / "out" / (tag(s, M, -1) + ".json")))
            except FileNotFoundError:
                print("%.1f | %d | нет данных" % (s, M))
                continue
            f, cp = circ(dp)
            _, cn = circ(dn)
            band = (f >= 13.5) & (f <= 15.0)
            dphi = np.degrees(np.unwrap(np.angle(cn["+"][0])) - np.unwrap(np.angle(cp["+"][0])))
            dphi = (dphi + 180) % 360 - 180 if False else dphi
            vals = [dphi[np.argmin(abs(f - x))] / LF for x in (13.5, 14.25, 15.0)]
            amp = min(20 * np.log10(abs(cp["+"][0][band])).min(), 20 * np.log10(abs(cn["+"][0][band])).min())
            xp = max(20 * np.log10(abs(cp["+"][1][band]) + 1e-9).max(), 20 * np.log10(abs(cn["+"][1][band]) + 1e-9).max())
            print("%.1f   | %4d     | %6.1f / %6.1f / %6.1f                | %7.2f                 | %6.1f"
                  % (s, M, vals[0], vals[1], vals[2], amp, xp))
