# -*- coding: utf-8 -*-
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from pathlib import Path
R=r"C:\WORK\antenna_check"
BEST = R+r"\cst_run\fr4e\V_b24_a10_S11.txt"
def load(p):
    xs=[]
    for line in Path(p).read_text(errors="replace").splitlines():
        t=line.replace(',','.').split()
        if len(t)>=2:
            try: xs.append((float(t[0]),float(t[1])))
            except ValueError: pass
    return xs
def v(s): return (1+10**(s/20.0))/(1-10**(s/20.0))
d = load(BEST)
fig = plt.figure(figsize=(14,6.5))
ax = fig.add_subplot(1,2,1)
ax.axvspan(824,960,color="#ffd9d9",alpha=.85,lw=0); ax.axvspan(1710,1990,color="#cfe3ff",alpha=.85,lw=0)
old = load(R+r"\data\archive_arm_121900\A34_W125_S11_dB.txt")
ax.plot([x*1000 for x,_ in old], [v(s) for _,s in old], color="#d1495b", ls="--", lw=1.4,
        label=u"ваша исходная: 3,71 / 5,24")
ax.plot([x*1000 for x,_ in d], [v(s) for _,s in d], color="#1f5fbf", lw=2.6,
        label=u"текущая на текстолите: 2,49 / 2,50")
ax.axhline(2.4,color="#111",ls="--",lw=1.2); ax.text(2630,2.5,u"цель 2,4",fontsize=9)
ax.set_xlim(600,3000); ax.set_ylim(1,8); ax.grid(alpha=.3)
ax.set_xlabel(u"Частота, МГц"); ax.set_ylabel(u"КСВН"); ax.legend(loc="upper center", fontsize=9)
ax.set_title(u"КСВН")
# --- чертёж ---
Wb, Wt, Ht, wa, Ha, La, gap = 24., 48., 54., 10., 26., 30., 1.5
ax2 = fig.add_subplot(1,2,2)
ax2.add_patch(plt.Rectangle((-Wt/2-3, gap), Wt+6, Ht+Ha+3, facecolor="#e8e2b8",
                            edgecolor="#b9b07a", lw=1.2, zorder=0))
ax2.add_patch(Polygon([(-Wb/2,gap),(Wb/2,gap),(Wt/2,gap+Ht),(-Wt/2,gap+Ht)],
                      closed=True, facecolor="#c8742e", edgecolor="#8a4a17", lw=1.3, zorder=2))
for sgn in (1,-1):
    x0 = sgn*(Wt/2) - (wa if sgn>0 else 0)
    ax2.add_patch(plt.Rectangle((min(x0,x0+wa), gap+Ht), wa, Ha, facecolor="#c8742e",
                                edgecolor="#8a4a17", lw=1.3, zorder=2))
    tx = (Wt/2-wa-La) if sgn>0 else (-Wt/2)
    ax2.add_patch(plt.Rectangle((tx, gap+Ht+Ha-wa), wa+La, wa, facecolor="#c8742e",
                                edgecolor="#8a4a17", lw=1.3, zorder=2))
ax2.add_patch(plt.Rectangle((-70,-5), 140, 5, facecolor="#b0b7bd", edgecolor="#6b7177", lw=1.2))
ax2.plot([0,0],[-5,gap], color="#c0392b", lw=2.5); ax2.plot(0,-2.5,marker="o",ms=7,color="#c0392b")
def dim(x1,y1,x2,y2,t,dx=0,dy=0):
    ax2.annotate("", xy=(x2,y2), xytext=(x1,y1), arrowprops=dict(arrowstyle="<->",color="#1f5fbf",lw=1.1))
    ax2.text((x1+x2)/2+dx,(y1+y2)/2+dy,t,color="#1f5fbf",fontsize=9,ha="center",
             bbox=dict(fc="white",ec="none",pad=1))
dim(-Wt/2, gap+Ht+6, Wt/2, gap+Ht+6, u"48", dy=3)
dim(-Wb/2, gap-6, Wb/2, gap-6, u"24", dy=-4)
dim(Wt/2+8, gap, Wt/2+8, gap+Ht, u"54", dx=6)
dim(Wt/2+22, gap+Ht, Wt/2+22, gap+Ht+Ha, u"26", dx=6)
ax2.text(0, gap+Ht+Ha+10, u"плечо 10 мм, загиб 30 мм", ha="center", fontsize=9, color="#8a4a17")
ax2.text(0, -14, u"земляной диск Ø140,  зазор 1,5 мм,  SMA снизу", ha="center", fontsize=9, color="#555")
ax2.text(-Wt/2-2, gap+4, u"текстолит\n0,8 мм", fontsize=8, color="#8a7a30")
ax2.set_xlim(-80,80); ax2.set_ylim(-22, gap+Ht+Ha+20); ax2.set_aspect("equal"); ax2.axis("off")
ax2.set_title(u"Чертёж: один контур 48 × 82 мм")
fig.tight_layout(); out=R+r"\cst_run\export\current.png"; fig.savefig(out,dpi=145)
Path(R+r"\cst_run\export\current_VSWR.txt").write_text(
  "Frequency_MHz\tVSWR\n"+"\n".join("%.1f\t%.4f"%(x*1000,v(s)) for x,s in d), encoding="utf-8")
print("saved")
for f in (0.824,0.89,0.96,1.71,1.85,1.99):
    c=min(d,key=lambda r:abs(r[0]-f)); print("  %5.0f МГц: %.2f" % (c[0]*1000, v(c[1])))
