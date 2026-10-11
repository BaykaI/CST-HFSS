# -*- coding: utf-8 -*-
from pathlib import Path
def load(p):
    d=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: d.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return d
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
R = r"C:\WORK\antenna_check\cst_run\plate_sweep"
for name, geom in (("S_H200", "H=200, верх=212, низ=19, зазор 1.5"),
                   ("S_wt240","H=170, верх=240, низ=16, зазор 1.5")):
    d = load(Path(R)/("%s_S11.txt"%name))
    print("=== %s   (%s) ===" % (name, geom))
    for lo,hi,t in ((0.824,0.960,"НИЖНЯЯ 824-960  "),(1.710,1.990,"ВЕРХНЯЯ 1710-1990")):
        sel=[(x,s) for x,s in d if lo<=x<=hi]
        w=max(sel,key=lambda r:r[1]); b=min(sel,key=lambda r:r[1])
        print("  %s худший %5.3f (%.0f МГц)  лучший %5.3f (%.0f МГц)  края: %.2f / %.2f"
              % (t, v(w[1]), w[0]*1000, v(b[1]), b[0]*1000, v(sel[0][1]), v(sel[-1][1])))
    # провал между полосами
    mid=[(x,v(s)) for x,s in d if 0.96<x<1.71]
    mx=max(mid,key=lambda r:r[1])
    print("  МЕЖДУ ПОЛОСАМИ: максимум КСВН %.2f на %.0f МГц" % (mx[1], mx[0]*1000))
    n=sum(1 for x,s in mid if v(s)>3)
    print("  КСВН>3 на %.0f%% промежутка 960-1710 МГц" % (100.0*n/len(mid)))
    print()
