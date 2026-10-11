# -*- coding: utf-8 -*-
"""Аттенюатор: перебор Rs плёнок при m = 1 и m = 0. Пропускание x->x, утечка y, |S11|."""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\fps")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
BASE = ["M4pi=1200", "La=22", "Lr=14", "Lt=4"] + sys.argv[2:]
RS = [float(x) for x in sys.argv[1].split(",")]
import os
MS = [float(x) for x in os.environ.get("ATT_M", "1,0").split(",")]
tg = lambda rs, m: "att_" + "_".join(a.replace("=", "") for a in BASE) + "_Rs%g_m%g" % (rs, m)


def run(a):
    rs, m = a
    if not (W / "out" / (tg(rs, m) + ".json")).exists():
        subprocess.run([PY, "-u", str(W / "faraday_att.py"), tg(rs, m), "m=%g" % m, "Rs=%g" % rs] + BASE,
                       capture_output=True, cwd=str(W), timeout=7200)


def db(d, k, band):
    return 20 * np.log10(np.abs(np.array([complex(*z) for z in d[k]]))[band] + 1e-12)


if __name__ == "__main__":
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(run, [(r, m) for r in RS for m in MS]))
    print("Rs  m | x->x дБ 13.5/14.25/15 | утечка y макс, дБ | |S11| макс, дБ")
    for r in RS:
        for m in MS:
            d = json.load(open(W / "out" / (tg(r, m) + ".json")))
            f = np.array(d["f"])
            band = (f >= 13.5) & (f <= 15.0)
            idx = [np.argmin(abs(f - q)) for q in (13.5, 14.25, 15.0)]
            z = [complex(*d["S2(1),1(1)"][i]) for i in idx]
            t = 20 * np.log10(np.abs(z))
            z0 = [complex(*json.load(open(W / "out" / (tg(r, MS[-1]) + ".json")))["S2(1),1(1)"][i]) for i in idx]
            ph = np.degrees(np.angle(np.array(z) / np.array(z0)))
            print("%4g %g | %6.2f / %6.2f / %6.2f | %6.1f | %6.1f | фаза отн. m=%g: %5.1f / %5.1f / %5.1f"
                  % (r, m, *t, db(d, "S2(2),1(1)", band).max(), db(d, "S1(1),1(1)", band).max(), MS[-1], *ph))
