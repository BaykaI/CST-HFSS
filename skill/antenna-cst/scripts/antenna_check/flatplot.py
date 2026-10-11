# -*- coding: utf-8 -*-
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
def load(p):
    xs=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: xs.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return list(zip(*xs))
def vs(s): return [(1+10**(x/20.0))/(1-10**(x/20.0)) for x in s]
R=r"C:\WORK\antenna_check"
fig, ax = plt.subplots(figsize=(11,6))
ax.axvspan(824,960,color="#ffd9d9",alpha=.85,lw=0); ax.axvspan(1710,1990,color="#cfe3ff",alpha=.85,lw=0)
for p,lab,c,ls,lw in (
  (R+r"\data\archive_arm_121900\A34_W125_S11_dB.txt", u"исходная конструкция:  3,71 / 5,24", "#d1495b","--",1.5),
  (R+r"\cst_run\export\flat_S11.txt",                u"плоский вариант, 1-й прогон:  3,68 / 2,63", "#1f5fbf","-",2.6)):
    if not Path(p).exists(): continue
    f,s=load(p); ax.plot([x*1000 for x in f], vs(s), color=c, ls=ls, lw=lw, label=lab)
ax.axhline(2,color="#111",ls=":",lw=1.3); ax.text(2620,2.12,u"КСВН = 2",fontsize=9)
ax.axhline(2.4,color="#888",ls="--",lw=1.0); ax.text(2620,2.52,u"цель 2,4",fontsize=9,color="#555")
ax.set_xlim(600,3000); ax.set_ylim(1,10); ax.grid(alpha=.3)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН")
ax.set_title(u"Плоский двухдиапазонный вариант: один контур 48 × 88 мм, без подгонки")
ax.legend(loc="upper center", fontsize=10)
fig.tight_layout(); out=R+r"\cst_run\export\flat_vswr.png"; fig.savefig(out,dpi=145)
print("saved", out)
d=[]
for line in Path(R+r"\cst_run\export\flat_S11.txt").read_text(errors="replace").splitlines():
    t=line.replace(',','.').split()
    if len(t)>=2:
        try: d.append((float(t[0]),float(t[1])))
        except ValueError: pass
Path(R+r"\cst_run\export\flat_VSWR.txt").write_text(
  "Frequency_MHz\tVSWR\n"+"\n".join("%.1f\t%.4f"%(x*1000,(1+10**(s/20.0))/(1-10**(s/20.0))) for x,s in d),
  encoding="utf-8")
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
runs=[];cur=None
for x,s in d:
    if v(s)<2.4:
        cur=[x,x] if cur is None else [cur[0],x]
    else:
        if cur: runs.append(cur); cur=None
if cur: runs.append(cur)
print("участки КСВН<2,4:", [(round(a*1000),round(b*1000)) for a,b in runs if (b-a)*1000>20])
