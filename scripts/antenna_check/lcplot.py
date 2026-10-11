# -*- coding: utf-8 -*-
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path
R=r"C:\WORK\antenna_check"
def load(p):
    xs=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: xs.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return xs
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
d = load(R+r"\cst_run\lc2\E_trap80_S11.txt")
prev = load(R+r"\cst_run\up2\B_wb44_S11.txt")
old = load(R+r"\data\archive_arm_121900\A34_W125_S11_dB.txt")
fig, ax = plt.subplots(figsize=(12,6.5))
ax.axvspan(824,960,color="#ffd9d9",alpha=.85,lw=0); ax.axvspan(1710,1990,color="#cfe3ff",alpha=.85,lw=0)
ax.plot([x*1000 for x,_ in old],[v(s) for _,s in old],color="#d1495b",ls="--",lw=1.3,
        label=u"ваша исходная:  3,71 / 5,24")
ax.plot([x*1000 for x,_ in prev],[v(s) for _,s in prev],color="#9a9a9a",lw=1.5,
        label=u"без контура:  2,28 / 2,17  (минимум низа вне полосы)")
ax.plot([x*1000 for x,_ in d],[v(s) for _,s in d],color="#1f5fbf",lw=2.7,
        label=u"с LC-контуром:  1,74 / 2,48  (минимумы 876 и 1877)")
for f,lab in ((892,u"центр 892"),(1850,u"центр 1850")):
    ax.axvline(f,color="#444",ls=":",lw=1.0)
ax.axhline(2.4,color="#111",ls="--",lw=1.1); ax.text(2620,2.5,u"цель 2,4",fontsize=9)
ax.set_xlim(600,3000); ax.set_ylim(1,8); ax.grid(alpha=.3)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН"); ax.legend(loc="upper center",fontsize=9.5)
ax.set_title(u"Запирающий LC-контур: минимумы встали в полосы")
fig.tight_layout(); fig.savefig(R+r"\cst_run\export\LC.png",dpi=150)
Path(R+r"\cst_run\export\LC_VSWR.txt").write_text(
  "Frequency_MHz\tVSWR\n"+"\n".join("%.1f\t%.4f"%(x*1000,v(s)) for x,s in d),encoding="utf-8")
print("saved")
for f in (0.824,0.876,0.96,1.71,1.877,1.99):
    c=min(d,key=lambda r:abs(r[0]-f)); print("  %5.0f МГц: %.2f" % (c[0]*1000, v(c[1])))
