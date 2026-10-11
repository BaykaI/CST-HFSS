# -*- coding: utf-8 -*-
import glob, json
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
# найти лучший по objective среди всех сохранённых кривых
best=None
for f in glob.glob(r"C:\WORK\antenna_check\cst_run\sweep*\*_S11.txt"):
    d=load(f)
    if len(d)<900: continue
    o=[]
    for lo,hi in ((0.824,0.960),(1.710,1.990)):
        sel=[s for x,s in d if lo<=x<=hi]
        if not sel: o=None; break
        o.append(v(max(sel)))
    if not o: continue
    obj=max(o)
    if best is None or obj<best[0]: best=(obj,f,d,o)
obj,f,d,o = best
print("ЛУЧШИЙ ВАРИАНТ:", Path(f).name)
print("objective (худший КСВН по обеим полосам): %.3f\n" % obj)
for lo,hi,name in ((0.824,0.960,"НИЖНЯЯ 824-960 МГц"),(1.710,1.990,"ВЕРХНЯЯ 1710-1990 МГц")):
    sel=[(x,s) for x,s in d if lo<=x<=hi]
    w=max(sel,key=lambda r:r[1]); b=min(sel,key=lambda r:r[1])
    print("%s" % name)
    print("   худший КСВН   %.3f  на %.1f МГц" % (v(w[1]), w[0]*1000))
    print("   лучший КСВН   %.3f  на %.1f МГц  (S11 = %.2f дБ)" % (v(b[1]), b[0]*1000, b[1]))
    print("   на краях:     %.3f на %.0f МГц  |  %.3f на %.0f МГц"
          % (v(sel[0][1]), sel[0][0]*1000, v(sel[-1][1]), sel[-1][0]*1000))
    n2=sum(1 for x,s in sel if v(s)<2.0)
    print("   доля полосы с КСВН<2:  %.0f%%\n" % (100.0*n2/len(sel)))
runs=[];cur=None
for x,s in d:
    if v(s)<2.0:
        if cur is None: cur=[x,x]
        else: cur[1]=x
    else:
        if cur: runs.append(cur); cur=None
if cur: runs.append(cur)
print("ВСЕ УЧАСТКИ С КСВН < 2:")
for a,bb in runs:
    if (bb-a)*1000 > 5: print("   %.0f - %.0f МГц  (ширина %.0f МГц)" % (a*1000, bb*1000, (bb-a)*1000))
# записать кривую КСВН
out = Path(r"C:\WORK\antenna_check\cst_run\export\best_VSWR.txt")
out.write_text("Frequency_MHz\tVSWR\n" + "\n".join("%.1f\t%.4f" % (x*1000, v(s)) for x,s in d), encoding="utf-8")
print("\nкривая КСВН сохранена:", out)
