import math, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\viv")
from taylor import taylor
z = np.load(r"C:\WORK\viv\strip\sA_S.npz"); f, S = z["f"], z["S"]
D = 11.505; k0 = 2*math.pi*14.25e9/299792458.0*1e-3
band = (f >= 13.5) & (f <= 15.0)
print("N по стороне | Тейлор | край/сосед | КСВН крайнего (оценка, связь с 7 соседями из полосы 8 эл.)")
for Nb in (8, 16, 32):
    for sl in (25, 30):
        w = np.array(taylor(Nb, sl, 4 if Nb == 8 else 5))
        worst = 0
        for th in (0, 15, 30):
            ph = np.exp(-1j*k0*np.arange(8)*D*math.sin(math.radians(th)))
            a = w[:8]*ph
            G = (S[:, 0, :8]*a[None, :]).sum(axis=1)/a[0]
            v = ((1+abs(G))/(1-np.clip(abs(G), 0, .999)))[band].max()
            worst = max(worst, v)
        print("   %2d        | %d дБ  | %.2f       | %.2f" % (Nb, sl, w[1]/w[0], worst))
