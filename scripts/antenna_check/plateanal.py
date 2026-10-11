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
d = load(r"C:\WORK\antenna_check\cst_run\export\plate_S11.txt")
print("точек:", len(d))
for lo,hi,name in ((0.824,0.960,"НИЖНЯЯ 824-960"),(1.710,1.990,"ВЕРХНЯЯ 1710-1990")):
    sel=[(x,s) for x,s in d if lo<=x<=hi]
    w=max(sel,key=lambda r:r[1]); b=min(sel,key=lambda r:r[1])
    print("%-18s худший КСВН %7.3f на %6.1f МГц | лучший %6.3f на %6.1f" %
          (name, v(w[1]), w[0]*1000, v(b[1]), b[0]*1000))
runs=[];cur=None
for x,s in d:
    if v(s)<2.0:
        if cur is None: cur=[x,x]
        else: cur[1]=x
    else:
        if cur: runs.append(cur); cur=None
if cur: runs.append(cur)
print("\nУЧАСТКИ КСВН < 2:")
for a,b in runs:
    if (b-a)*1000>5: print("   %.0f - %.0f МГц   ширина %.0f МГц" % (a*1000,b*1000,(b-a)*1000))
runs3=[];cur=None
for x,s in d:
    if v(s)<3.0:
        if cur is None: cur=[x,x]
        else: cur[1]=x
    else:
        if cur: runs3.append(cur); cur=None
if cur: runs3.append(cur)
print("УЧАСТКИ КСВН < 3:")
for a,b in runs3:
    if (b-a)*1000>5: print("   %.0f - %.0f МГц   ширина %.0f МГц" % (a*1000,b*1000,(b-a)*1000))
print("\nКСВН по частотам:")
for f in (0.8,0.824,0.9,0.96,1.2,1.5,1.71,1.85,1.99,2.2,2.5,3.0):
    c=min(d,key=lambda r:abs(r[0]-f))
    print("   %5.0f МГц: %6.2f" % (c[0]*1000, v(c[1])))
