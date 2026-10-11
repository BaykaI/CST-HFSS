import math, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\viv")
from taylor import taylor
z = np.load(r"C:\WORK\viv\strip\sA_S.npz"); f, S = z["f"], z["S"]
N, D = 8, 11.505
x = (np.arange(N) - (N - 1) / 2) * D
k0 = 2 * math.pi * 14.25e9 / 299792458.0 * 1e-3
band = (f >= 13.5) & (f <= 15.0)
for name, w in (("Тейлор 30", np.array(taylor(N, 30, 4))), ("равномерное", np.ones(N))):
    a = w * np.exp(-1j * k0 * x * math.sin(math.radians(30)))
    G = np.einsum("fmn,n->fm", S, a) / a[None, :]
    fi = np.where(band)[0][np.argmax(abs(G[band, 0]))]
    print("%s, луч 30°, крайний элемент 1, худшая частота %.2f ГГц: |Г| = %.3f (КСВН %.2f)" % (name, f[fi], abs(G[fi, 0]), (1+abs(G[fi,0]))/(1-abs(G[fi,0]))))
    for n in range(4):
        c = S[fi, 0, n] * a[n] / a[0]
        print("   вклад от элемента %d: |S1%d|=%.3f (%.1f дБ), a%d/a1=%.2f -> |вклад|=%.3f" % (n + 1, n + 1, abs(S[fi, 0, n]), 20*np.log10(abs(S[fi,0,n])), n+1, abs(a[n]/a[0]), abs(c)))
