# -*- coding: utf-8 -*-
"""Фазовая постоянная круговой волны в намагниченном стержне по двум длинам (20 и 22 мм):
beta = -(phi(22) - phi(20)) / 2 мм - однозначно. Дифференциальная фаза = beta(m=-1) - beta(m=+1)."""
import json
import math
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

W = Path(r"C:\WORK\fps")
PY = r"C:\Program Files\CST Studio Suite 2026\Python\python.exe"
S_LIST = [3.1, 3.4, 3.6, 3.8]
M_LIST = [1200, 1600, 2200]
LENS = (20.0, 22.0)


def tag(s, M, sg, L):
    return "fb_s%.1f_M%d_%s_L%g" % (s, M, "p" if sg > 0 else "n", L)


def run(a):
    s, M, sg, L = a
    t = tag(s, M, sg, L)
    if not (W / "out" / (t + ".json")).exists():
        subprocess.run([PY, "-u", str(W / "faraday_section.py"), t, "s=%g" % s, "M4pi=%g" % M, "Lf=%g" % L,
                        "mlev=1", "msign=%g" % sg], capture_output=True, cwd=str(W), timeout=3600)


def co_plus(t):
    d = json.load(open(W / "out" / (t + ".json")))
    f = np.array(d["f"])
    T = np.zeros((len(f), 2, 2), complex)
    for i in (1, 2):
        for j in (1, 2):
            T[:, i - 1, j - 1] = [complex(*z) for z in d["S2(%d),1(%d)" % (i, j)]]
    e = np.array([1, 1j]) / math.sqrt(2)
    return f, (T @ e) @ e.conj()


if __name__ == "__main__":
    jobs = [(s, M, sg, L) for s in S_LIST for M in M_LIST for sg in (1, -1) for L in LENS]
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(run, jobs))
    res = {}
    print("s, мм | 4πMr | β+(m=+1), β+(m=-1) °/мм на 14.25 | Δβ °/мм: 13.5 / 14.25 / 15 | длина на 360° (15 ГГц), мм | потери дБ/мм макс.")
    for s in S_LIST:
        for M in M_LIST:
            try:
                beta, loss = {}, 0
                for sg in (1, -1):
                    f, a = co_plus(tag(s, M, sg, LENS[0]))
                    _, b = co_plus(tag(s, M, sg, LENS[1]))
                    dph = np.angle(b / a)                          # набег на 2 мм, однозначно (-180..180)
                    beta[sg] = -np.degrees(dph) / (LENS[1] - LENS[0])
                    band = (f >= 13.5) & (f <= 15.0)
                    loss = max(loss, (-20 * np.log10(abs(b[band]) / abs(a[band]))).max() / (LENS[1] - LENS[0]))
                db = beta[-1] - beta[1]
                v = [db[np.argmin(abs(f - x))] for x in (13.5, 14.25, 15.0)]
                i0 = np.argmin(abs(f - 14.25))
                L360 = 360 / abs(v[2]) if abs(v[2]) > 0.1 else float("inf")
                res["%.1f_%d" % (s, M)] = dict(db=v, b_plus=float(beta[1][i0]), b_minus=float(beta[-1][i0]))
                print("%.1f   | %4d | %6.1f  %6.1f                        | %5.2f / %5.2f / %5.2f          | %6.1f                   | %.4f"
                      % (s, M, beta[1][i0], beta[-1][i0], v[0], v[1], v[2], L360, loss))
            except Exception as e:
                print("%.1f | %d | ошибка %s" % (s, M, e))
    (W / "out" / "beta_scan.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
