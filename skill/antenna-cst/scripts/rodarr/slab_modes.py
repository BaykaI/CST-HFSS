"""TE_n0 modes of an x-layered dielectric-loaded rectangular waveguide (PEC at x=0 and x=a).
Transverse resonance via transfer matrix of (Ey, dEy/dx). Nonmagnetic approximation."""
import numpy as np
from scipy.optimize import brentq

def det(beta2, layers, k0):
    # layers: list of (thickness, eps); Ey(0)=0, dEy/dx(0)=1; require Ey(a)=0
    y, dy = 0.0, 1.0
    for t, e in layers:
        kx2 = k0**2 * e - beta2
        if kx2 > 0:
            kx = np.sqrt(kx2); c, s = np.cos(kx*t), np.sin(kx*t)
            y, dy = y*c + dy*s/kx, -y*kx*s + dy*c
        elif kx2 < 0:
            g = np.sqrt(-kx2); c, s = np.cosh(g*t), np.sinh(g*t)
            y, dy = y*c + dy*s/g, y*g*s + dy*c
        else:
            y, dy = y + dy*t, dy
    return y

def modes(layers, f):
    k0 = 2*np.pi*f/3e8*1e-3  # rad/mm
    emax = max(e for _, e in layers)
    b2 = np.linspace(1e-6, k0**2*emax*0.99999, 20000)
    v = np.array([det(x, layers, k0) for x in b2])
    roots = []
    for i in range(len(b2)-1):
        if np.sign(v[i]) != np.sign(v[i+1]):
            roots.append(np.sqrt(brentq(det, b2[i], b2[i+1], args=(layers, k0))))
    return sorted(roots, reverse=True), k0

if __name__ == "__main__":
    import sys
    a, wt, tw, ew, ef, ec = 10, 5, 1.2, 2.55, 15, 20
    side = (a - wt)/2
    for name, L in {
        "empty eps_w": [(a, ew)],
        "toroid section": [(side, ew), (tw, ef), (wt-2*tw, ec), (tw, ef), (side, ew)],
        "solid slab wt eps15": [(side, ew), (wt, 15), (side, ew)],
    }.items():
        for f in (13.585, 14.3, 15.015):
            r, k0 = modes(L, f*1e9)
            print(f"{name:22s} f={f:6.3f}  n_eff: " + ", ".join(f"{x/k0:.3f}" for x in r))
