# -*- coding: utf-8 -*-
"""Сверка чисел финалиста по файлам FD (res.npz и metrics.json) независимо от скриптов ветки F1.

  python -B verify.py [имя ...]     по умолчанию F1_c2_fd, F1_c2_fd_full и старые размеры S1_e2_fd, TD S1_e2
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(r"C:\WORK\cube_ant")
FD = ROOT / "fdcheck"
RUNS = ROOT / "runs"
BANDS = {"B8": (0.880, 0.960), "B3": (1.710, 1.880)}
FC = {"B8": 0.920, "B3": 1.795}
FZ = [0.880, 0.920, 0.960, 1.710, 1.795, 1.880]


def load(name):
    p = FD / name / "res.npz"
    if p.exists():
        z = np.load(p)
        m = json.load(open(FD / name / "metrics.json", encoding="utf-8"))
        return np.asarray(z["f"], float), np.asarray(z["s11"], complex), np.asarray(z["K"], float), m, "FD"
    z = np.load(RUNS / name / "s11.npz")
    m = json.load(open(RUNS / name / "metrics.json", encoding="utf-8"))
    return np.asarray(z["f"], float), np.asarray(z["s11"], complex), np.asarray(z["K"], float), m, "TD"


def kv(s):
    g = np.abs(s)
    return (1 + g) / (1 - np.minimum(g, 0.99999))


def band15(f, k, fc, thr=1.5):
    """Непрерывная полоса K <= thr вокруг fc с линейной интерполяцией границ."""
    i0 = int(np.argmin(np.abs(f - fc)))
    if k[i0] > thr:
        return None
    lo = hi = i0
    while lo > 0 and k[lo - 1] <= thr:
        lo -= 1
    while hi < len(f) - 1 and k[hi + 1] <= thr:
        hi += 1
    def cr(i, j):
        return float(f[i] + (thr - k[i]) / (k[j] - k[i]) * (f[j] - f[i]))
    a = cr(lo - 1, lo) if lo > 0 else float(f[lo])
    b = cr(hi, hi + 1) if hi < len(f) - 1 else float(f[hi])
    return a, b


def summary(name):
    f, s, K, m, kind = load(name)
    k = kv(s)
    out = dict(name=name, kind=kind, n=len(f), df=float(np.median(np.diff(f))), dK_file=float(np.abs(k - K).max()))
    Z = 50 * (1 + s) / (1 - s)
    for b, (a, c) in BANDS.items():
        sel = (f >= a - 1e-9) & (f <= c + 1e-9)
        ke = np.interp([a, c], f, k)
        kmax = max(float(k[sel].max()), float(ke.max()))
        w = np.where((f > a - 0.12) & (f < c + 0.12))[0]
        mins = [(round(float(f[i]) * 1000, 1), round(float(k[i]), 3)) for i in w[1:-1]
                if k[i] < k[i - 1] and k[i] <= k[i + 1] and k[i] < 2.0]
        bb = band15(f, k, FC[b])
        out[b] = dict(kmax=round(kmax, 3), edges=[round(float(x), 3) for x in ke], mins=mins,
                      b15=[round(1000 * x, 1) for x in bb] if bb else None,
                      mins_inside=all(a <= x / 1000 <= c for x, _ in mins if _ < 1.5) if mins else False)
    out["Z"] = {("%.0f" % (1000 * x)): "%.1f %+.1fj" % (np.interp(x, f, Z.real), np.interp(x, f, Z.imag)) for x in FZ}
    mm = m.get("metrics") or {}
    if kind == "FD":
        out["file_metrics"] = {b: (mm[b]["kmax"], mm[b]["band15"], mm[b]["mins"]) for b in BANDS}
        lg = m.get("log", {}).get("summary", {})
        out["solver_min"] = round(m.get("t_solve_min", 0) or 0, 1)
        out["peak_mem_gb"] = lg.get("peak_mem_gb")
        p = m.get("log", {}).get("passes", [])
        out["tets_last"] = p[-1].get("cells") if p else None
        out["dof_last"] = max([q.get("dof", 0) for q in p] or [0])
        out["sym"] = m.get("sym")
        out["dS"] = m.get("dS")
    else:
        out["file_metrics"] = {b: (m["K"][b], m["band15"][b]) for b in BANDS}
    return out


if __name__ == "__main__":
    names = sys.argv[1:] or ["F1_c2_fd", "F1_c2_fd_full", "S1_e2_fd", "S1_e2"]
    for nm in names:
        print(json.dumps(summary(nm), ensure_ascii=False))
