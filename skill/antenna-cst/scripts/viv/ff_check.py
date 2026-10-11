import math, sys
import numpy as np
sys.path.insert(0, r"C:\WORK\viv")
from taylor import taylor
from beam_stats import cut, stats
z = np.load(r"C:\WORK\viv\work\arr8eA_ff_ff.npz")
th, ph, Et, Ep, cal = z["theta"], z["phi"], z["Et"], z["Ep"], float(z["cal"])
N, D = 8, 11.505
idx = np.arange(N*N); xi = (idx % N - 3.5)*D; yj = (idx//N - 3.5)*D
k0 = 2*math.pi*14.25e9/299792458.0*1e-3
u = np.sin(np.radians(th))*np.cos(np.radians(ph)); v = np.sin(np.radians(th))*np.sin(np.radians(ph))
def pat(a): return cal*(abs(a@Et)**2+abs(a@Ep)**2)/(abs(a)**2).sum()
for sl, cst_tag in ((30, "v2t"), (25, None)):
    w = np.array(taylor(N, sl, 4)); amp = w[idx % N]*w[idx//N]
    for t0, p0, tagc, pl in ((0, 0, "_b00", 0), (0, 0, "_b00", 90), (30, 0, "_be30", 0), (30, 90, "_bh30", 90)):
        u0 = math.sin(math.radians(t0))*math.cos(math.radians(p0)); v0 = math.sin(math.radians(t0))*math.sin(math.radians(p0))
        G = pat(amp*np.exp(-1j*k0*(xi*u0+yj*v0)))
        m1 = ph == pl; m2 = ph == (pl+180) % 360
        t = np.concatenate([-th[m2][::-1], th[m1]]); g = np.concatenate([G[m2][::-1], G[m1]])
        o = np.argsort(t); t, g = t[o], 10*np.log10(g[o]); _, k = np.unique(t, return_index=True); t, g = t[k], g[k]
        s = stats(list(t), list(g))
        extra = ""
        if cst_tag:
            try:
                c = stats(*cut(cst_tag + tagc, pl)); extra = "  | CST прямой (решётка v2): G %.1f, УБЛ %.1f" % (c["peak"], c["sll"])
            except Exception: pass
        # где максимум УБЛ на полусфере
        i = np.argmax(G); main = (u-u[i])**2+(v-v[i])**2 < 0.30**2
        j = np.where(~main)[0][np.argmax(G[~main])]
        print("Тейлор %d, луч (%d,%d), сечение phi=%d: G %.1f дБи, УБЛ в сечении %.1f дБ; на полусфере %.1f дБ при theta=%g phi=%g%s"
              % (sl, t0, p0, pl, s["peak"], s["sll"], 10*np.log10(G[j]/G[i]), th[j], ph[j], extra))
