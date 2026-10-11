# -*- coding: utf-8 -*-
import math
from pathlib import Path
def load(p):
    xs=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: xs.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return xs
d=load(r"C:\WORK\antenna_check\data\archive_arm_121900\A34_W125_S11_dB.txt")
print("points:",len(d),"range:",d[0][0],"..",d[-1][0])
bands=[(824,960,"NIZ 824-960"),(1710,1990,"VERH 1710-1990")]
for lo,hi,name in bands:
    sel=[(f,s) for f,s in d if lo<=f<=hi]
    if not sel:
        sel=[(f*1000,s) for f,s in d if lo<=f*1000<=hi]
    worst=max(sel,key=lambda r:r[1])
    g=10**(worst[1]/20.0); v=(1+g)/(1-g)
    best=min(sel,key=lambda r:r[1])
    print("%-16s n=%4d  worst S11=%.3f dB @ %.1f -> VSWR=%.3f | min S11=%.3f dB @ %.1f"
          % (name,len(sel),worst[1],worst[0],v,best[1],best[0]))
