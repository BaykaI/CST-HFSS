# -*- coding: utf-8 -*-
import math
from pathlib import Path
def load(p, col=1):
    xs=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: xs.append((float(t[0]),float(t[col])))
            except ValueError: pass
    return xs
bands=[(0.824,0.960,"824-960 MHz"),(1.710,1.990,"1710-1990 MHz")]
def report(tag, s11):
    print(tag, " points=%d  f=%.3f..%.3f GHz" % (len(s11), s11[0][0], s11[-1][0]))
    res=[]
    for lo,hi,name in bands:
        sel=[(f,s) for f,s in s11 if lo<=f<=hi]
        w=max(sel,key=lambda r:r[1]); b=min(sel,key=lambda r:r[1])
        g=10**(w[1]/20.0); v=(1+g)/(1-g)
        res.append(v)
        print("   %-14s worst S11 %7.3f dB @ %6.1f MHz -> VSWR %6.3f | min %7.3f dB @ %6.1f MHz"
              % (name, w[1], w[0]*1000, v, b[1], b[0]*1000))
    print("   objective (max VSWR) = %.3f" % max(res))
    return res
mine = load(r"C:\WORK\antenna_check\cst_run\export\S1_1.txt")
ref  = load(r"C:\WORK\antenna_check\data\archive_arm_121900\A34_W125_S11_dB.txt")
r1=report("MY REBUILD ", mine)
print()
r2=report("REFERENCE  ", ref)
print()
v = load(r"C:\WORK\antenna_check\cst_run\export\VSWR1.txt")
for lo,hi,name in bands:
    sel=[x for f,x in v if lo<=f<=hi]
    print("VSWR curve from CST, %-14s max=%.3f min=%.3f" % (name, max(sel), min(sel)))
print("\nVSWR<2 bands (my rebuild):")
runs=[]; cur=None
for f,x in v:
    if x<2.0:
        if cur is None: cur=[f,f]
        else: cur[1]=f
    else:
        if cur: runs.append(cur); cur=None
if cur: runs.append(cur)
for a,b in runs: print("   %.0f - %.0f MHz" % (a*1000,b*1000))
