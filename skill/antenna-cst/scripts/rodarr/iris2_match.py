"""Two-diaphragm analytic matching (shunts b1@z1, b2@z2 below the aperture) from no-iris cell data.
Cost = max( VSWR_broadside/1.25 , VSWR_scans/1.5 ).   usage: python iris2_match.py <rce_tag>"""
import json, os, sys
import numpy as np
from scipy.optimize import minimize
from iris_match import beta, hi_from_b, F0, LW, ROOT   # noqa (iris_match parses argv[1] too)

d = json.load(open(os.path.join(ROOT, f"rce_{sys.argv[1]}.json")))
sc = {}
for k, r in d["res"].items():
    f = np.array(r["f"]); s = np.array([complex(*z) for z in r["s11"]]); b = (f >= 13.585) & (f <= 15.015)
    sc[k] = (f[b], s[b])


def net(g_port, f, x):
    b1, z1, b2, z2 = x                       # z1 < z2 (z1 closer to aperture)
    # start from the load reflection referenced at the port, move to z1 (closest to the load)
    gl = g_port * np.exp(2j * beta(f) * (LW - z1))
    y = (1 - gl) / (1 + gl) + 1j * b1 * beta(f) / beta(F0)
    g1 = (1 - y) / (1 + y)                            # just below diaphragm 1 (at z1)
    g2 = g1 * np.exp(-2j * beta(f) * (z2 - z1))       # at z2 (further from load)
    y = (1 - g2) / (1 + g2) + 1j * b2 * beta(f) / beta(F0)
    return (1 - y) / (1 + y) * np.exp(-2j * beta(f) * (LW - z2))


def vs(g):
    a = abs(g).max(); return (1 + a) / (1 - a)


def cost(x):
    b1, z1, b2, z2 = x
    if not (6.8 <= z1 < z2 - 1.5 and z2 <= 14.5) or min(b1, b2) < 0:
        return 99
    return max(vs(net(s, f, x)) / (1.25 if k == "0.0,0.0" else 1.5) for k, (f, s) in sc.items())


best = None
for z1 in np.arange(7, 12.1, 1.0):
    for z2 in np.arange(z1 + 2, 14.6, 1.0):
        for b1 in (0.1, 0.3, 0.6):
            for b2 in (0.1, 0.3, 0.6):
                r = minimize(cost, [b1, z1, b2, z2], method="Nelder-Mead", options={"xatol": 1e-3, "fatol": 1e-4, "maxiter": 400})
                if best is None or r.fun < best.fun:
                    best = r
b1, z1, b2, z2 = best.x
print(f"cost {best.fun:.3f}:  b1={b1:.3f} @ {z1:.2f} mm (hi~{hi_from_b(b1):.2f})   b2={b2:.3f} @ {z2:.2f} mm (hi~{hi_from_b(b2):.2f})")
for k, (f, s) in sc.items():
    print(f"   {k}: no iris {vs(s):.3f} -> {vs(net(s, f, best.x)):.3f}")
json.dump({"b1": b1, "z1": z1, "hi1": hi_from_b(b1), "b2": b2, "z2": z2, "hi2": hi_from_b(b2)},
          open(os.path.join(ROOT, f"iris2_{sys.argv[1]}.json"), "w"))
