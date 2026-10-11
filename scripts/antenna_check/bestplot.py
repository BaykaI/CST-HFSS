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
curves=[(R+r"\data\archive_arm_121900\A34_W125_S11_dB.txt", u"ваша исходная:  3,71 / 5,24","#d1495b","--",1.4),
        (R+r"\cst_run\export\flat_S11.txt",                u"плоский, 1-й прогон:  3,68 / 2,63","#9a9a9a","-",1.4),
        (R+r"\cst_run\flat4\W_b24_h40_S11.txt",            u"после подбора питания:  2,59 / 2,55","#1f5fbf","-",2.6)]
for p,lab,c,ls,lw in curves:
    if not Path(p).exists(): continue
    f,s=load(p); ax.plot([x*1000 for x in f], vs(s), color=c, ls=ls, lw=lw, label=lab)
ax.axhline(2.4,color="#111",ls="--",lw=1.2); ax.text(2630,2.5,u"цель 2,4",fontsize=9)
ax.axhline(2,color="#555",ls=":",lw=1.0); ax.text(2630,2.05,u"КСВН 2",fontsize=8,color="#555")
ax.set_xlim(600,3000); ax.set_ylim(1,8); ax.grid(alpha=.3)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН")
ax.set_title(u"Плоский двухдиапазонный: один контур, обе полосы сбалансированы")
ax.legend(loc="upper center", fontsize=9.5)
fig.tight_layout(); out=R+r"\cst_run\export\best_flat.png"; fig.savefig(out,dpi=145)
print("saved", out)
d=[]
for line in Path(R+r"\cst_run\flat4\W_b24_h40_S11.txt").read_text(errors="replace").splitlines():
    t=line.replace(',','.').split()
    if len(t)>=2:
        try: d.append((float(t[0]),float(t[1])))
        except ValueError: pass
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
Path(R+r"\cst_run\export\best_flat_VSWR.txt").write_text(
  "Frequency_MHz\tVSWR\n"+"\n".join("%.1f\t%.4f"%(x*1000,v(s)) for x,s in d), encoding="utf-8")
print("\nКСВН по точкам:")
for f in (0.824,0.89,0.96,1.71,1.85,1.99):
    c=min(d,key=lambda r:abs(r[0]-f)); print("  %5.0f МГц: %.2f" % (c[0]*1000, v(c[1])))
