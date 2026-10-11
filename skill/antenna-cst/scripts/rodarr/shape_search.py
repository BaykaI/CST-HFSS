"""Fast search of cross-like apertures with low side lobes over the whole scan sector.
Element pattern: average embedded pattern of the 4 central elements of the full-wave 28-element cross
(14.3 GHz). Array factor with ideal phases; optional fixed amplitude taper (unequal feed divider).
Metric: worst SLL over scan set {0; 15, 30 deg in phi = 0, 45, 90} (whole hemisphere outside main lobe)."""
import json, os
import numpy as np
from cascade import RadArray, RES, F0, C0, beam_stats_true as beam_stats

arr = RadArray("cross2")
k0 = 2 * np.pi * F0 / C0
th, ph = np.radians(arr.th)[:, None], np.radians(arr.ph)[None, :]
U, V = np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph)
cen = [i for i, (x, y) in enumerate(arr.xy) if abs(x) < 7 and abs(y) < 6]
Eref = sum(arr.E[F0][i] * np.exp(-1j * k0 * (arr.xy[i, 0] * U + arr.xy[i, 1] * V))[None] for i in cen) / len(cen)
SCANS = [(0, 0)] + [(t, p) for t in (15, 30) for p in (0, 45, 90)]


def grid(n):
    c = (n - 1) / 2
    return [(ix, iy, (ix - c) * 12.0, (iy - c) * 10.0) for iy in range(n) for ix in range(n)]


def shape(n, arm_lo, arm_hi, corner=0):
    """cross on an n x n grid: arms = rows/cols arm_lo..arm_hi; corner>0 adds a filled 'rounded' core."""
    out = []
    c = (n - 1) / 2
    for ix, iy, x, y in grid(n):
        inarm = arm_lo <= ix <= arm_hi or arm_lo <= iy <= arm_hi
        core = corner > 0 and np.hypot(ix - c, iy - c) <= corner   # filled round core
        if inarm or core:
            out.append((x, y))
    return np.array(out)


def taper(xy, kind, ped=0.35):
    if kind == "uniform":
        return np.ones(len(xy))
    rx, ry = abs(xy[:, 0]).max() + 6, abs(xy[:, 1]).max() + 5
    if kind == "cos":        # separable raised-cosine on pedestal, applied along the arm direction
        return (ped + (1 - ped) * np.cos(np.pi * xy[:, 0] / (2 * rx)) ** 2) * (ped + (1 - ped) * np.cos(np.pi * xy[:, 1] / (2 * ry)) ** 2)
    if kind == "radial":
        r = np.hypot(xy[:, 0] / rx, xy[:, 1] / ry)
        return ped + (1 - ped) * np.cos(np.pi * np.clip(r, 0, 1) / 2) ** 2


def evaluate(xy, w):
    res = {}
    for t, p in SCANS:
        u0, v0 = np.sin(np.radians(t)) * np.cos(np.radians(p)), np.sin(np.radians(t)) * np.sin(np.radians(p))
        AF = (w[:, None, None] * np.exp(1j * k0 * (xy[:, 0, None, None] * (U - u0) + xy[:, 1, None, None] * (V - v0)))).sum(0)
        E = Eref * AF[None]
        # realized gain for total source power sum(w^2) (lossless unequal divider)
        G = 10 * np.log10(np.maximum(arr.C * (abs(E[0]) ** 2 + abs(E[1]) ** 2) / (w ** 2).sum(), 1e-12))
        res[f"{t},{p}"] = beam_stats(arr, G)
    return res


cands = {
    "cross2 (2-ряд, 28)": (shape(8, 3, 4), "uniform"),
    "cross4 (4-ряд, 48)": (shape(8, 2, 5), "uniform"),
    "cross4 + cos-спад (48)": (shape(8, 2, 5), "cos"),
    "cross3 9x9 (3-ряд, 45)": (shape(9, 3, 5), "uniform"),
    "cross3 9x9 + cos (45)": (shape(9, 3, 5), "cos"),
    "cross2 + круг.ядро r2.5": (shape(8, 3, 4, corner=2.6), "uniform"),
    "cross2 + круг.ядро r2.5 + cos": (shape(8, 3, 4, corner=2.6), "cos"),
    "cross2 + cos": (shape(8, 3, 4), "cos"),
    "cross4 + круг.ядро r3.2": (shape(8, 2, 5, corner=3.3), "uniform"),
    "cross4 + радиальный спад": (shape(8, 2, 5), "radial"),
    "full 8x8 (64)": (shape(8, 0, 7), "uniform"),
    "full 8x8 + cos (64)": (shape(8, 0, 7), "cos"),
}
table = {}
for name, (xy, tk) in cands.items():
    w = taper(xy, tk)
    r = evaluate(xy, w)
    worst = max(v["SLL"] for v in r.values())
    g0 = r["0,0"]["G"]; g30 = min(r[f"30,{p}"]["G"] for p in (0, 45, 90))
    table[name] = {"N": len(xy), "worst_SLL": worst, "G0": g0, "G30min": g30,
                   "SLL": {k: round(v["SLL"], 1) for k, v in r.items()}}
    print(f"{name:26s} N={len(xy):3d}  G0={g0:5.1f}  G30min={g30:5.1f} dBi  worst SLL={worst:6.1f} dB   "
          + " ".join(f"{k}:{v['SLL']:.1f}" for k, v in r.items()))
json.dump(table, open(os.path.join(RES, "shape_search.json"), "w"), ensure_ascii=False)
