# -*- coding: utf-8 -*-
"""Сердцевина Фарадея: m = +1 .. -1 (9 уровней), линейная x -> x: фаза относительно m=+1,
кросс-поляризация x -> y, потери, взаимность (S1,2 vs S2,1)."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\fps")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
EXTRA = sys.argv[1:]                       # напр. Lf=34 Lp=3.1
suf = "_".join(a.replace("=", "") for a in EXTRA)
import os
M = [float(x) for x in os.environ["CORE_M"].split(",")] if "CORE_M" in os.environ else \
    [1.0, 0.75, 0.5, 0.25, 0.0, -0.25, -0.5, -0.75, -1.0]
tg = lambda m: "core%s_m%+.2f" % (("_" + suf) if suf else "", m)


def run(m):
    if not (W / "out" / (tg(m) + ".json")).exists():
        subprocess.run([PY, "-u", str(W / "faraday_core.py"), tg(m), "m=%g" % m] + EXTRA,
                       capture_output=True, cwd=str(W), timeout=3600)


def load(m):
    d = json.load(open(W / "out" / (tg(m) + ".json")))
    f = np.array(d["f"])
    g = lambda k: np.array([complex(*z) for z in d[k]])
    return f, g("S2(1),1(1)"), g("S2(2),1(1)"), g("S1(1),2(1)"), g("S1(1),1(1)")


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(run, M))
    f, t0, _, _, _ = load(1.0)
    band = (f >= 13.5) & (f <= 15.0)
    fi = [np.argmin(abs(f - x)) for x in (13.5, 14.25, 15.0)]
    prev = np.zeros(len(f))
    acc = np.zeros(len(f))
    last = t0
    print("  m    | фаза x->x отн. m=+1, °: 13.5 / 14.25 / 15 | кросс x->y, дБ (макс) | |S21| мин, дБ | |S11| макс, дБ | невзаимность, °")
    for m in M:
        f, t, x, t12, s11 = load(m)
        acc += np.angle(t / last)                 # накопление по шагам m (однозначно)
        last = t
        ph = -np.degrees(acc)                     # задержка относительно m = +1
        nr = np.degrees(np.angle(t12[band] / t[band]))
        print(" %+.2f | %7.1f / %7.1f / %7.1f               | %6.1f               | %6.2f        | %6.1f         | %5.1f"
              % (m, ph[fi[0]], ph[fi[1]], ph[fi[2]], 20 * np.log10(abs(x[band])).max(),
                 20 * np.log10(abs(t[band])).min(), 20 * np.log10(abs(s11[band])).max(), abs(nr).max()))
