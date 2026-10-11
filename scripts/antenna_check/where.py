# -*- coding: utf-8 -*-
from pathlib import Path
import glob
def load(p):
    d=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: d.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return d
for name,p in [("w4.3", r"cst_run\sweep9\w4.3_S11.txt"),
               ("w4.6", r"cst_run\sweep9\w4.6_S11.txt"),
               ("H_arm36_gap07", r"cst_run\sweep10\H_arm36_gap07_S11.txt"),
               ("D_arm38_w46", r"cst_run\sweep10\D_arm38_w46_S11.txt")]:
    f = Path(r"C:\WORK\antenna_check")/p
    if not f.exists(): continue
    d = load(f)
    print("--- %s" % name)
    for lo,hi,tag in [(0.824,0.960,"низ 824-960"),(1.710,1.990,"верх 1710-1990")]:
        sel=[(x,s) for x,s in d if lo<=x<=hi]
        w=max(sel,key=lambda r:r[1]); g=10**(w[1]/20.0)
        edge_lo=sel[0]; edge_hi=sel[-1]
        v=lambda s:(1+10**(s/20.0))/(1-10**(s/20.0))
        print("   %-15s худшая точка %6.1f МГц  КСВН %.2f   | край %.0f: %.2f   край %.0f: %.2f"
              % (tag, w[0]*1000, (1+g)/(1-g), edge_lo[0]*1000, v(edge_lo[1]), edge_hi[0]*1000, v(edge_hi[1])))
