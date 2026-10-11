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
d = load(r"C:\WORK\antenna_check\cst_run\export\flatrap12_S11.txt")
print("точек:", len(d))
print(" частота   S11 дБ    КСВН")
for f in (0.6,0.824,0.89,0.96,1.2,1.5,1.71,1.85,1.99,2.3,3.0):
    c=min(d,key=lambda r:abs(r[0]-f)); print("  %5.0f МГц  %7.2f  %8.2f" % (c[0]*1000,c[1],v(c[1])))
res=[(round(d[i][0]*1000),round(d[i][1],1)) for i in range(1,len(d)-1)
     if d[i][1]<d[i-1][1] and d[i][1]<=d[i+1][1] and d[i][1]<-4]
print("\nрезонансы глубже -4 дБ:", res)
for lo,hi,n in ((0.824,0.960,"нижняя 824-960"),(1.710,1.990,"верхняя 1710-1990")):
    sel=[s for x,s in d if lo<=x<=hi]
    print("%s: худший КСВН %.2f" % (n, v(max(sel))))
