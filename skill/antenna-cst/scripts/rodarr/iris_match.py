"""Analytic design of the capacitive matching diaphragm from unit-cell data computed WITHOUT it.
Diaphragm = shunt susceptance jb(f) = jb0*beta(f)/beta(f0) at distance zi below the aperture
(TE10 line in the eps_w-filled a x b guide); minimax of |Gamma| over the band and all scan states.
usage: python iris_match.py <rce_tag> [Lw]"""
import json, os, sys
import numpy as np

ROOT = r"C:\Users\koste\HFSS\CST_Ku_rod_array\results"
tag = sys.argv[1]
LW = float(sys.argv[2]) if len(sys.argv) > 2 else 16.0
A, B, EPS, F0 = 10.0, 5.0, 2.55, 14.3
d = json.load(open(os.path.join(ROOT, f"rce_{tag}.json")))


def beta(f):
    k0 = 2 * np.pi * f / 299.792458
    return np.sqrt(EPS * k0 ** 2 - (np.pi / A) ** 2)


def hi_from_b(b0, f=F0):
    """Thin capacitive iris (Marcuvitz): B/Y0 = 4b/lg * ln csc(pi d / 2b), d = b - 2 hi."""
    lg = 2 * np.pi / beta(f)
    x = np.exp(-b0 * lg / (4 * B))           # = sin(pi d / 2b)
    dgap = 2 * B / np.pi * np.arcsin(x)
    return (B - dgap) / 2


def matched(g_port, f, b0, zi):
    L = LW - zi
    g = g_port * np.exp(2j * beta(f) * L)
    y = (1 - g) / (1 + g) + 1j * b0 * beta(f) / beta(F0)
    return (1 - y) / (1 + y) * np.exp(-2j * beta(f) * L)


scans = {}
for k, r in d["res"].items():
    f = np.array(r["f"]); s = np.array([complex(*z) for z in r["s11"]])
    bd = (f >= 13.585) & (f <= 15.015)
    scans[k] = (f[bd], s[bd])
best = (9, None)
for b0 in np.linspace(0, 1.2, 121):
    for zi in np.arange(7.0, 15.01, 0.1):
        w = max(abs(matched(s, f, b0, zi)).max() for f, s in scans.values())
        if w < best[0]:
            best = (w, (b0, zi))
w, (b0, zi) = best
print(f"no iris:   " + "  ".join(f"{k}: VSWR {(1+abs(s).max())/(1-abs(s).max()):.3f}" for k, (f, s) in scans.items()))
print(f"best b0={b0:.3f} at zi={zi:.1f} mm -> hi~{hi_from_b(b0):.2f} mm;  worst VSWR {(1+w)/(1-w):.3f}")
for k, (f, s) in scans.items():
    g = abs(matched(s, f, b0, zi)).max()
    print(f"   {k}: VSWR {(1+g)/(1-g):.3f}")
json.dump({"b0": b0, "zi": zi, "hi": hi_from_b(b0), "vswr": (1 + w) / (1 - w)},
          open(os.path.join(ROOT, f"iris_{tag}.json"), "w"))
