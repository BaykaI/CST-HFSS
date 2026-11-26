import json, sys
sys.path.insert(0, r"C:\WORK\patch24\meta"); sys.path.insert(0, r"C:\WORK\patch24\meta\panel_k\KB_")
import mslib
from enq import check
ring = dict(Nm=1, pm=60, am=25, wm=1.5, cm=0, tm=0.8, gm=24, Sm=60, rot=0)
for am, pm in ((14, 40), (16, 40), (18, 40), (20, 40), (22, 40), (16, 36), (18, 44), (20, 42)):
    P = dict(ring, low=dict(Nm=2, Nmy=1, pm=pm, am=am, wm=1.5, tm=0.8, gm=3.0, Sm=60, rot=45))
    e, hc = check(P)
    F = dict(mslib.MS_DEFAULT, **P["low"])
    print(am, pm, e or "ok", "%.2f" % hc, [tuple(round(v, 1) for v in c) for _, _, _, c in mslib.ring_polys(F)])
print(mslib.BASE)
